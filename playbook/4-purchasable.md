# 4. Purchasable

Findable is not enough. An agent acting for a customer needs **a clear price, and one plain link that finishes the job without a login, a call or a CAPTCHA.**

## Do this

1. **State the offer in the page text.** Say what it is, how much it costs and what is included. A starting price or "free quote" is fine. Match it in JSON-LD (`templates/offer.jsonld`). The price appears in three places, which are the text, the data and the payment link, and it must be the same in all three.
2. **Pick the path with the fewest moving parts.**

| The business sells | Use | Why |
|---|---|---|
| Fixed-price service, deposit, gift card, or simple product | Hosted payment link (Stripe Payment Links, Square payment link, PayPal) | No code. Works on any site. Owner creates it in their own account in about 10 minutes. |
| Jobs that need a time slot | Booking page with live availability (Square Appointments, Acuity, Calendly, Cal.com, or the platform's own) | Agents can see real slots and finish. |
| Quote-first work | A form that asks only what the owner needs, plus a promise: "Reply with dates within X hours." | It is honest, and agents can use an inbox that answers with concrete dates. |
| Many products | The platform's store (Shopify, Square Online, Squarespace Commerce, WooCommerce) | Keep their checkout and do not hand-build one. |

3. **Link it** from the page that shows the price. Use a normal text link ("Book and pay online") and do not hide it behind a widget.
4. **Remove blockers on the buy or book step.** These are CAPTCHA, forced account creation, phone-only booking, SMS codes and popups. The audit flags CAPTCHA. Some booking vendors run an invisible CAPTCHA you cannot turn off. Test it (step 5) and say so if an AI stops there.
5. **Publish the rules** on one page in plain text. Cover refund, cancellation, deposit and sales tax handling. Agents and customers both look for them.

## Owner-only steps (you cannot do these)

1. Create or log in to the payment account and finish identity checks.
2. Create the payment link or booking page and send you the **public** URL.
3. Decide deposits and what stays human (for example contracts).
4. Check local rules for the trade (licensing, sales tax, anything regulated). If the business sells anything regulated, say so and stop, because the owner decides.

## Do not

- Do not build card forms or store card data.
- Do not charge per booking through any scheme unless the owner understands the fee rules for their trade.
- Do not promise "AI checkout". Open agent-payment standards are new and change quickly. Check the processor's current docs before claiming support, and use plain hosted links today.
