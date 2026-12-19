# 2. Findable

AIs name businesses whose facts they can read, agree across sources, and quote. Run the audit, then fix from the top down.

```
python tools/audit.py https://site.com --services "A,B" --areas "Town1,Town2"
```

| Check | Why it matters | Fix |
|---|---|---|
| `phone_text`, `email_text` | An agent that reads page text cannot read a phone number inside an image or a widget. In a real test, Grok said it saw no phone on a homepage and had to cross-check other sites. | Put them in the text of the homepage. Make the phone a `tel:` link. |
| `one_phone` | Different numbers on different pages read as an unreliable business. | Keep one number and delete the others. |
| `business_data`, `data_matches_page` | JSON-LD is the cleanest thing for a machine to read. | Paste `templates/localbusiness.jsonld` filled from `facts.yaml` into the site head. Phone must match the page. |
| `services_listed`, `area_listed` | Assistants match the customer's words ("gutter cleaning in Fenmore") to words on the site. | Name each service and each town in plain sentences. Add a "Call or text" line. Add an "N years serving TOWN" line if true. |
| `title`, `description` | These are the first lines a crawler quotes. | Write name, service and town in one sentence. |
| `ai_bots_allowed` | `Disallow: /` for AI bots makes the site invisible to AI search. Some hosts block them by default. | Use `templates/robots.txt`. Blocking training-only bots (Google-Extended, Applebot-Extended) does not hurt visibility and is the owner's choice. |
| `not_noindex` | A leftover "noindex" from site setup hides everything. | Remove it. |
| `text_without_js` | Many agents do not run JavaScript. | Make key facts appear in the page HTML. Ask the platform how. |
| `sitemap`, `llms_txt` | A sitemap helps crawlers. `llms.txt` is a proposal with unproven effect, and it costs five minutes. | Do them last, and only if the host allows root files. |

Work in this order. Start with phone and email text, then one phone, JSON-LD, services and towns, and robots. Do the rest after that. Re-run the audit after each group and keep the output.
