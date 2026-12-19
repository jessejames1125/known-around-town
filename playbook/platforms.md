# Site builders and what you can edit

Platforms change. Check the builder's current help page before telling the owner something is impossible. This table is a starting point and not a promise.

| Platform | JSON-LD and meta | robots.txt | llms.txt and sitemap | Notes |
|---|---|---|---|---|
| Hand-coded or static host | Edit the HTML head | Edit the file | Add files | Easiest. |
| WordPress | SEO plugin or theme head | Plugin or file | Plugin or file | Check an SEO plugin is not set to "discourage search engines". |
| Shopify | Theme code (`theme.liquid`, product templates) | `robots.txt.liquid` | Sitemap automatic | Products already emit Product data. Check price matches. |
| Squarespace | Settings, Advanced, Code Injection (header) | Generated for you; there are crawler toggles in settings | Sitemap automatic; no arbitrary root files | Skip llms.txt. Check AI-crawler toggles are not blocking. |
| Wix | Per-page SEO settings, Custom Code | Editable in SEO tools | Sitemap automatic | Wix pages often need JavaScript; confirm facts show in the HTML. |
| GoDaddy builder | Limited head access | Limited | Sitemap automatic | If JSON-LD cannot be added, put the facts in page text and fix listings harder. |
| Facebook page only, or no site | n/a | n/a | n/a | Offer to build a one-page site first. Do not pretend a page is a site. |

When a platform blocks a fix, tell the owner which fix is blocked, which check will keep failing, and what they can do instead. Never leave a check failing without telling them.
