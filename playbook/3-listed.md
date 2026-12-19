# 3. Listed

AIs also read what other sites say about the business. If those sites disagree with the website, trust drops. In one real test Gemini named a business with long-standing directory and map listings. In the same test Grok flagged one whose directory numbers did not match.

You prepare the text. **The owner does every claim and verification** (postcards, phone codes, logins).

## The set that matters, in order

1. **Google Business Profile** at business.google.com. It is the most important one for local. Enter the exact name, address, phone, hours, categories, services and photos.
2. **Apple Business Connect** at businessconnect.apple.com. It feeds Apple Maps and Siri.
3. **Bing Places** at bingplaces.com. It feeds Bing and the assistants built on it.
4. **Yelp, a Facebook page, and the owner's trade directory** (for example Angi, Houzz, Healthgrades, Avvo or TripAdvisor, whichever fits).
5. **Data aggregators** push to many small directories. Skip them unless the owner has a budget, and never pay without a yes from the owner.

## Steps

1. For each listing, search the business name. Record whether it was found, and the name, address and phone shown.
2. Write a table with the listing, URL, what it shows, and whether it matches `facts.yaml` (yes or no).
3. For each mismatch or missing listing, write the exact text to enter for each field.
4. Hand the owner a numbered list such as "1. Open this link. 2. Click Claim. 3. Enter the code sent to your phone." Give one action per step.
5. Add the final listing URLs to `facts.yaml` under `profiles`, and to `sameAs` in the JSON-LD.

## Reviews

Ask real customers, all of them, the same way, with no reward. Ask what they valued (for example quick scheduling). Never write, edit or buy reviews. Google bans rewards and asking only happy customers.
