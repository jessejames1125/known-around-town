# 3. Listed

AIs also read what other sites say about the business. If those disagree with the website, trust drops. In one real test Gemini named a business with long-standing directory and map listings, and Grok flagged one whose directory numbers did not match.

You prepare the text. **The owner does every claim and verification** (postcards, phone codes, logins).

## The set that matters, in order

1. **Google Business Profile**: business.google.com. Most important for local. Exact name, address, phone, hours, categories, services, photos.
2. **Apple Business Connect**: businessconnect.apple.com. Feeds Apple Maps and Siri.
3. **Bing Places**: bingplaces.com. Feeds Bing and the assistants built on it.
4. **Yelp, Facebook page, and the owner's trade directory** (e.g. Angi, Houzz, Healthgrades, Avvo, TripAdvisor, whichever fits).
5. **Data aggregators** push to many small directories. Skip unless the owner has a budget; never pay without a yes from the owner.

## Steps

1. For each, search the business name. Record: found / not found, and the name, address and phone shown.
2. Write a table: listing, URL, what it shows, matches `facts.yaml` yes/no.
3. For each mismatch or missing listing, write the exact text to enter. One line per field.
4. Hand the owner a numbered list: "1. Open this link. 2. Click Claim. 3. Enter the code sent to your phone." One action per step.
5. Add the final listing URLs to `facts.yaml` under `profiles`, and to `sameAs` in the JSON-LD.

## Reviews

Ask real customers, all of them, the same way, with no reward. Ask what they valued (for example quick scheduling). Never write, edit or buy reviews. Google bans rewards and asking only happy customers.
