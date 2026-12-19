# Instructions for the AI agent

A business owner pointed you at this repo. Your job is to make their website easy for AI agents to find, trust and buy from, and then to prove it. These agents include ChatGPT, Claude, Gemini, Perplexity, Grok and the browsing agents built on them. The owner is not technical. Use plain words and short messages.

The owner wants this outcome. A customer asks an AI "find me a <their trade> in <their town> and book me". The AI names this business and can finish the booking or payment.

## Rules that never bend

1. **Never invent a fact.** Do not make up hours, years in business, prices, reviews, awards, licenses or service areas. Never use fake or paid-for reviews. If a fact is not on their site or in what they told you, ask for it.
2. **Never ask the owner to paste a secret** (API key, password, card number) into chat. The owner creates and verifies payment accounts in their own browser. You work only with the public link they give you.
3. **One number, one price, everywhere.** Phone, address, hours and every price must match across the site, structured data, payment link and listings.
4. **Back up first, change one thing, re-run the audit.** Before editing a live site, save a copy of every file you touch (or note the platform's undo). Show the owner each change before it goes live unless they said "just do it".
5. **Do not touch checkout code or payment settings.** Never build a card form. Link to the processor's hosted page instead.
6. **Say what you could not do.** If a step needs the owner (a verification code, a login, a payment), put it on their list and do not claim it is done.
7. **Claims need proof.** "Fixed" means you re-ran `tools/audit.py` or the AI test and can quote the result. If you cannot quote a result, write NOT VERIFIED.

## The job, in order

Read `playbook/` files only as you reach each step.

| Step | Do | File |
|---|---|---|
| 0 | Tell the owner in three lines what will happen and what you need from them. | this file |
| 1 | Collect the business facts into `facts.yaml` (copy `templates/facts.yaml`). Read their site first. Then ask one message of questions for what is missing. | `playbook/1-facts.md` |
| 2 | Run the audit. Fix what is failing, highest severity first. | `playbook/2-findable.md` |
| 3 | Make the business exist in the places AIs read: Google, Apple, Bing, Yelp, industry directories. You prepare and the owner verifies. | `playbook/3-listed.md` |
| 4 | Make it purchasable with a price and one plain link to pay or book. | `playbook/4-purchasable.md` |
| 5 | Ask real AI assistants the customer question, save the answers, report before and after. | `playbook/5-prove-it.md` |

The audit command needs Python 3.9+ and nothing to install.

```
python tools/audit.py https://their-site.com --services "A,B" --areas "Town1,Town2"
```

Different site builders limit what you can edit, so check `playbook/platforms.md` before step 2.

## What to tell the owner at the end (100 words, no more)

1. Score before and after (checks passing out of total).
2. What AI assistants said before and after, quoted.
3. Their to-do list. It holds only what you could not do, numbered, one action each, with the exact link.

## What this repo is not

This repo is not SEO tricks, not a ranking guarantee and not an agency. No one can promise an AI will name a business. The work here removes the reasons an AI cannot or will not name it, and it measures the result.
