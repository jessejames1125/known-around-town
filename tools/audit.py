#!/usr/bin/env python3
"""known-around-town audit: can an AI agent find, trust and buy from this website?

Standard library only. Reads a live site (or a folder of files) and prints what to fix first.

    python tools/audit.py https://example.com
    python tools/audit.py --dir examples/fixed --base https://example.com
    python tools/audit.py https://example.com --json

Exit code 1 if any "high" check fails, so it can gate a deploy.
Every verdict carries evidence: the text that passed, or "not found".
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

UA = "known-around-town-audit/0.1 (+owner-run site check)"
MAX_BYTES = 1_000_000
FOLLOW = re.compile(r"contact|service|about|book|schedul|appointment|shop|product|price|pricing|menu|order|buy|cart|checkout|pay", re.I)
MAX_EXTRA_PAGES = 6

PHONE = re.compile(r"(?<!\d)(?:\+?1[\s.\-]?)?\(?([2-9]\d{2})\)?[\s.\-]+(\d{3})[\s.\-](\d{4})(?!\d)")
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
PRICE = re.compile(r"(?:\$|USD\s?)\s?\d[\d,]*(?:\.\d{2})?|\bfrom \$\d+|\bfree (?:quote|estimate)", re.I)

PAY_HOSTS = ("buy.stripe.com", "checkout.stripe.com", "square.link", "checkout.square.site",
             "squareup.com/pay", "paypal.com/ncp", "paypal.me", "paypal.com/checkoutnow",
             "pay.shopify.com", "cdn.shopify.com", "/cart", "/checkout", "gumroad.com",
             "lemonsqueezy.com", "checkout.", "pay.", "venmo.com", "cash.app")
BOOK_HOSTS = ("calendly.com", "acuityscheduling.com", "as.me", "cal.com", "squareup.com/appointments",
              "square.site/book", "setmore.com", "simplybook.me", "booksy.com", "vagaro.com",
              "mindbodyonline.com", "opentable.com", "resy.com", "jobber.com", "housecallpro.com",
              "calendar.google.com/calendar/appointments", "book.", "/book", "/booking", "/schedule",
              "/appointment")
CAPTCHA = ("recaptcha", "hcaptcha", "turnstile", "captcha")
AI_BOTS = ("GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
           "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended")
BIZ_TYPES = {"localbusiness", "store", "restaurant", "professionalservice", "homeandconstructionbusiness",
             "plumber", "electrician", "roofingcontractor", "hvacbusiness", "locksmith", "movingcompany",
             "housepainter", "generalcontractor", "autorepair", "dentist", "physician", "beautysalon",
             "hairsalon", "healthandbeautybusiness", "legalservice", "accountingservice", "realestateagent",
             "childcare", "dryCleaningOrLaundry".lower(), "foodestablishment", "cafeorcoffeeshop", "bakery",
             "organization", "onlinestore", "autodealer", "gym", "sportsactivitylocation", "veterinarycare",
             "lodgingbusiness", "hotel", "entertainmentbusiness", "financialservice", "insuranceagency",
             "selfstorage", "travelagency", "photographer", "cleaningservice"}
OFFER_TYPES = {"offer", "product", "service", "aggregateoffer", "menuitem", "event"}


def digits(m):
    return m.group(1) + m.group(2) + m.group(3)


class Page(HTMLParser):
    """Collects visible text, links, meta tags, JSON-LD and embeds from one HTML page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.links, self.imgs, self.embeds, self.scripts = [], [], [], [], []
        self.meta, self.jsonld, self.forms = {}, [], 0
        self.title = ""
        self._skip = 0
        self._ld = None
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag in ("script", "style", "noscript"):
            self._skip += 1
            if tag == "script":
                if a.get("type", "").lower() == "application/ld+json":
                    self._ld = []
                if a.get("src"):
                    self.scripts.append(a["src"])
        elif tag == "title":
            self._in_title = True
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "img":
            self.imgs.append(a.get("src", ""))
        elif tag in ("iframe", "embed"):
            self.embeds.append(a.get("src", ""))
        elif tag == "form":
            self.forms += 1
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self._skip = max(0, self._skip - 1)
            if tag == "script" and self._ld is not None:
                raw = "".join(self._ld)
                self._ld = None
                try:
                    self.jsonld.append(json.loads(raw))
                except ValueError:
                    self.jsonld.append({"_invalid": raw[:200]})
        elif tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._ld is not None:
            self._ld.append(data)
        elif self._in_title:
            self.title += data
        elif not self._skip:
            self.text.append(data)

    @property
    def visible(self):
        return re.sub(r"\s+", " ", " ".join(self.text)).strip()


def walk_ld(node):
    """Yield every dict in a JSON-LD structure, including @graph and nested values."""
    if isinstance(node, list):
        for n in node:
            yield from walk_ld(n)
    elif isinstance(node, dict):
        yield node
        for v in node.values():
            if isinstance(v, (dict, list)):
                yield from walk_ld(v)


def ld_types(node):
    t = node.get("@type", [])
    t = [t] if isinstance(t, str) else t
    return {str(x).rsplit("/", 1)[-1].lower() for x in t}


class Fetcher:
    def __init__(self, base, folder=None):
        self.base = base.rstrip("/") + "/"
        self.folder = Path(folder) if folder else None

    def get(self, url):
        """Return (status, content_type, text). Status 0 means unreachable."""
        if self.folder:
            path = urllib.parse.urlsplit(url).path.lstrip("/") or "index.html"
            f = self.folder / path
            if f.is_dir():
                f = f / "index.html"
            if not f.is_file():
                return 404, "", ""
            ctype = "text/html" if f.suffix in (".html", ".htm") else "text/plain"
            return 200, ctype, f.read_text(encoding="utf-8", errors="replace")
        if urllib.parse.urlsplit(url).scheme not in ("http", "https"):
            return 0, "", ""
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                body = r.read(MAX_BYTES).decode(r.headers.get_content_charset() or "utf-8", "replace")
                return r.status, r.headers.get("Content-Type", ""), body
        except urllib.error.HTTPError as e:
            return e.code, e.headers.get("Content-Type", "") if e.headers else "", ""
        except (urllib.error.URLError, TimeoutError, ValueError):
            return 0, "", ""


def crawl(fetch, start):
    pages, seen, queue = {}, set(), [start]
    host = urllib.parse.urlsplit(fetch.base).netloc
    while queue and len(pages) < 1 + MAX_EXTRA_PAGES:
        url = queue.pop(0)
        url = urllib.parse.urldefrag(url)[0]
        if url in seen:
            continue
        seen.add(url)
        status, ctype, body = fetch.get(url)
        if status != 200 or "html" not in ctype.lower():
            if url == start:
                pages[url] = None
            continue
        p = Page()
        p.feed(body)
        pages[url] = p
        for href in p.links:
            full = urllib.parse.urljoin(url, href)
            sp = urllib.parse.urlsplit(full)
            if sp.scheme in ("http", "https") and sp.netloc == host and FOLLOW.search(sp.path):
                queue.append(full)
    return pages


CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")


def clean(text):
    """Site text is untrusted. Strip control characters so it cannot drive the terminal, and cap length."""
    return CONTROL.sub("?", str(text))[:300]


def check(id_, severity, ok, evidence, fix):
    evidence = clean(evidence)
    return {"id": id_, "severity": severity, "status": ok, "evidence": evidence, "fix": fix}


def audit(fetch, services=(), areas=()):
    start = fetch.base
    pages = crawl(fetch, start)
    home = pages.get(start)
    out = []
    if home is None:
        return [check("reachable", "high", "fail", "homepage did not return an HTML page",
                      "Make the homepage load as plain HTML at the address you gave.")]
    live = [p for p in pages.values() if p]
    all_text = " ".join(p.visible for p in live)
    home_text = home.visible

    out.append(check("https", "high", "pass" if start.startswith("https://") or fetch.folder else "fail",
                     start, "Serve the site over https. Most hosts turn this on in one setting."))

    # Findable: facts as plain text
    m = PHONE.search(home_text)
    out.append(check("phone_text", "high", "pass" if m else "fail", m.group(0) if m else "not found in homepage text",
                     "Put the phone number in the page text, not only in an image or a widget."))
    tel = [h for p in live for h in p.links if h.lower().startswith("tel:")]
    out.append(check("phone_link", "low", "pass" if tel else "fail", tel[0] if tel else "not found",
                     'Make the number a tap-to-call link: <a href="tel:+12535550142">.'))
    nums = {digits(x) for p in live for x in PHONE.finditer(p.visible)}
    out.append(check("one_phone", "high", "pass" if len(nums) <= 1 else "fail",
                     ", ".join(sorted(nums)) or "no numbers", "Show one number everywhere. Delete or fix the others."))
    e = EMAIL.search(home_text)
    out.append(check("email_text", "medium", "pass" if e else "fail", e.group(0) if e else "not found in homepage text",
                     "Put a working email address in the page text."))
    out.append(check("title", "medium", "pass" if home.title.strip() else "fail", home.title.strip() or "not found",
                     "Give the homepage a <title> with the business name and what it does."))
    d = home.meta.get("description", "").strip()
    out.append(check("description", "medium", "pass" if d else "fail", d or "not found",
                     'Add <meta name="description" content="..."> with services and town in one sentence.'))
    robots_meta = home.meta.get("robots", "").lower()
    out.append(check("not_noindex", "high", "fail" if "noindex" in robots_meta else "pass", robots_meta or "no robots meta",
                     "Remove the noindex tag. It hides the site from search and AI."))
    js_only = len(home_text) < 200 and len(home.scripts) >= 3
    out.append(check("text_without_js", "medium", "fail" if js_only else "pass",
                     f"{len(home_text)} characters of text, {len(home.scripts)} scripts",
                     "Agents often do not run JavaScript. Make key facts appear in the HTML itself."))

    # Facts the owner supplied
    if services:
        miss = [s for s in services if s.lower() not in all_text.lower()]
        out.append(check("services_listed", "medium", "fail" if miss else "pass",
                         ("missing: " + ", ".join(miss)) if miss else "all named", "Name each service in plain words on the site."))
    if areas:
        miss = [a for a in areas if a.lower() not in all_text.lower()]
        out.append(check("area_listed", "medium", "fail" if miss else "pass",
                         ("missing: " + ", ".join(miss)) if miss else "all named", "Name each town or county you serve."))

    # Structured data
    nodes = [n for p in live for j in p.jsonld for n in walk_ld(j)]
    biz = [n for n in nodes if ld_types(n) & BIZ_TYPES]
    good = [n for n in biz if n.get("name") and n.get("telephone") and n.get("address")]
    out.append(check("business_data", "high", "pass" if good else "fail",
                     good[0].get("name", "") if good else ("incomplete: " + str(sorted(ld_types(biz[0]))) if biz else "no LocalBusiness JSON-LD"),
                     "Add LocalBusiness JSON-LD with name, telephone, address (templates/localbusiness.jsonld)."))
    if good:
        ld_phone = {re.sub(r"\D", "", str(n.get("telephone")))[-10:] for n in good}
        same = not nums or ld_phone <= nums
        out.append(check("data_matches_page", "high", "pass" if same else "fail",
                         f"data {sorted(ld_phone)} vs page {sorted(nums)}", "Make the JSON-LD phone the same as the visible phone."))
    offers = [n for n in nodes if (ld_types(n) & OFFER_TYPES) and (n.get("offers") or n.get("price") or n.get("priceSpecification"))]
    out.append(check("offer_data", "medium", "pass" if offers else "fail",
                     (offers[0].get("name") or "offer found") if offers else "no Offer, Product or Service with a price",
                     "Describe what you sell with a price in JSON-LD (templates/offer.jsonld)."))
    bad = [j for p in live for j in p.jsonld if isinstance(j, dict) and "_invalid" in j]
    if bad:
        out.append(check("jsonld_valid", "high", "fail", bad[0]["_invalid"], "Fix the JSON-LD so it parses as JSON."))

    # Site-level files
    rs, _, robots = fetch.get(urllib.parse.urljoin(start, "/robots.txt"))
    blocked = blocked_bots(robots) if rs == 200 else []
    out.append(check("ai_bots_allowed", "high", "fail" if blocked else "pass",
                     ("blocked: " + ", ".join(blocked)) if blocked else ("robots.txt allows" if rs == 200 else "no robots.txt (everything allowed)"),
                     "Remove Disallow rules for AI search and assistant bots. Keep training-bot blocks only if the owner chose that."))
    ls, lt, llms = fetch.get(urllib.parse.urljoin(start, "/llms.txt"))
    ok_llms = ls == 200 and "html" not in lt.lower() and llms.lstrip().startswith("#")
    out.append(check("llms_txt", "low", "pass" if ok_llms else "fail", "found" if ok_llms else "not found",
                     "Optional and unproven: add /llms.txt (templates/llms.txt). Skip if the host cannot serve a root file."))
    ss, st, _ = fetch.get(urllib.parse.urljoin(start, "/sitemap.xml"))
    has_map = ss == 200 or bool(re.search(r"(?im)^sitemap:", robots))
    out.append(check("sitemap", "low", "pass" if has_map else "fail", "found" if has_map else "not found",
                     "Publish /sitemap.xml and list it in robots.txt."))

    # Purchasable
    links = [urllib.parse.urljoin(start, h).lower() for p in live for h in p.links] + \
            [e.lower() for p in live for e in p.embeds]
    pay = [l for l in links if any(h in l for h in PAY_HOSTS)]
    book = [l for l in links if any(h in l for h in BOOK_HOSTS)]
    form = sum(p.forms for p in live)
    out.append(check("buy_or_book_path", "high", "pass" if (pay or book or form) else "fail",
                     (pay or book or ["a form on the site"])[0] if (pay or book or form) else "no payment link, booking link or form",
                     "Give agents one plain link to buy or book. See playbook/4-purchasable.md."))
    out.append(check("payment_link", "medium", "pass" if pay else "fail", pay[0] if pay else "no hosted payment link",
                     "Create a hosted payment link in your payment account and link it from the page that names the price."))
    prices = PRICE.search(all_text)
    out.append(check("price_in_text", "medium", "pass" if prices else "fail", prices.group(0) if prices else "no price or 'free quote' in text",
                     "State a price, a starting price, or 'free quote' in the page text."))
    gate = [s for p in live for s in p.scripts + p.embeds if any(c in s.lower() for c in CAPTCHA)]
    gate += [c for p in live for c in CAPTCHA if c in " ".join(p.scripts).lower()]
    out.append(check("no_captcha_on_path", "medium", "fail" if gate else "pass", gate[0] if gate else "none seen",
                     "A CAPTCHA stops agents on the buy or book step. Use a quieter spam filter on that step."))
    return out


def blocked_bots(robots):
    """Names from AI_BOTS that robots.txt blocks from the whole site, directly or through '*'."""
    groups, cur, agents = {}, [], False
    for raw in robots.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = (x.strip() for x in line.split(":", 1))
        k = k.lower()
        if k == "user-agent":
            if agents:
                cur.append(v.lower())
            else:
                cur, agents = [v.lower()], True
            for a in cur:
                groups.setdefault(a, [])
        elif k in ("disallow", "allow"):
            agents = False
            for a in cur:
                groups[a].append((k, v))
    def whole_site_blocked(rules):
        allow_root = any(k == "allow" and v in ("/", "") for k, v in rules)
        return any(k == "disallow" and v == "/" for k, v in rules) and not allow_root
    star = whole_site_blocked(groups.get("*", []))
    out = []
    for b in AI_BOTS:
        rules = groups.get(b.lower())
        if b == "Google-Extended" or b == "Applebot-Extended":
            continue  # training opt-outs: the owner's choice, never a visibility problem
        if (rules is not None and whole_site_blocked(rules)) or (rules is None and star):
            out.append(b)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", nargs="?", help="site address, e.g. https://example.com")
    ap.add_argument("--dir", help="audit a folder of files instead of fetching")
    ap.add_argument("--base", help="address the folder would be served at (with --dir)", default="https://example.com")
    ap.add_argument("--services", help="comma list the site must name", default="")
    ap.add_argument("--areas", help="comma list of towns the site must name", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not (a.url or a.dir):
        ap.error("give a site address or --dir")
    base = a.url or a.base
    if "://" not in base:
        base = "https://" + base
    fetch = Fetcher(base, a.dir)
    res = audit(fetch, [s.strip() for s in a.services.split(",") if s.strip()],
                [s.strip() for s in a.areas.split(",") if s.strip()])
    if a.json:
        print(json.dumps(res, indent=2))
    else:
        order = {"high": 0, "medium": 1, "low": 2}
        fails = sorted((r for r in res if r["status"] == "fail"), key=lambda r: order[r["severity"]])
        passed = len(res) - len(fails)
        print(f"{passed} of {len(res)} checks pass for {fetch.base}\n")
        for r in fails:
            print(f"[{r['severity'].upper():6}] {r['id']}: {r['evidence']}\n         fix: {r['fix']}")
        if not fails:
            print("Nothing to fix.")
    return 1 if any(r["status"] == "fail" and r["severity"] == "high" for r in res) else 0


if __name__ == "__main__":
    sys.exit(main())
