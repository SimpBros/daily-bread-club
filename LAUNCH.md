# Daily Bread Club — remaining steps

Built November 29, 2026 (America/Chicago). Standalone $1/month morning verse email. The public site does not mention any other project or brand.

- Repo: https://github.com/SimpBros/daily-bread-club (public)
- Site: https://simpbros.github.io/daily-bread-club/
- Local source: `/workspace/daily-bread-club/`

The site is live with an **Opens soon** button. Membership, email sending, and any custom domain are still waiting on the steps below. Nothing has been spent, and no posts have been published.

## 1. A dedicated Stripe account (required to open membership)

Create a **new, free** Stripe account whose statement name is Daily Bread Club. Do not reuse a Stripe account that bills under another business name; that name would appear on the member’s card statement.

Then, on that account:

1. Create a product, “Daily Bread Club membership,” priced at $1 USD per month (recurring).
2. Create a Payment Link or Checkout for that price. After payment, redirect to `https://simpbros.github.io/daily-bread-club/thanks.html`.
3. Turn on the Stripe Customer Portal so members can cancel themselves.
4. Set a statement descriptor such as `DAILY BREAD CLUB`.
5. Connect this new account (not some other existing account) when checkout is ready to be wired up.
6. After the connection, a restricted read-only key and the Payment Link can be added, `paymentLink` in `site/config.js` can be set, and the button can change from **Opens soon** to **Join the club · $1/month**.

Until that account exists, leave the button as it is.

## 2. A free email sender (required to deliver the morning note)

Recommended: a free **Brevo** account (up to 300 emails/day as of November 2026). Alternatives and the reason for the recommendation are in `SEND-PLAN.md`.

Nate would need to:

1. Create the free Brevo account (no paid plan).
2. Verify a from-address. A domain with SPF/DKIM is better; see step 3.
3. Add repo secrets: `BREVO_API_KEY`, `FROM_EMAIL`, `STRIPE_KEY`, `STRIPE_PRICE_ID`, and `MAILING_ADDRESS` (plus optional `PORTAL_URL` and `FROM_NAME`).
4. Provide a physical mailing address for the email footer (required for U.S. commercial email). Do not put a home address on the public web page if that is a concern; it belongs in the secret and the email footer.

The send workflow is already in the repo and exits cleanly until those secrets exist. No test mail has been sent.

## 3. Optional custom domain (about $12 a year)

Not required. The site works on GitHub Pages for free. A custom domain would need a spend yes (typical Namecheap cost is about $12 a year) and would also be the right place to hang the sending domain for Brevo. No domain has been purchased for this club.

## 4. January and later readings

The starter bank covers December 1–31, 2026 only. Further months should be written, with the same official BSB wording check, before December 31 so the morning emails can continue.

## 5. Draft posts, not published

Five draft launch posts are in `drafts/launch-posts.md`. They have not been posted, and they should not be posted until membership can actually open (otherwise the button still says Opens soon).

## Checklist

- [ ] New Stripe account named Daily Bread Club
- [ ] $1/month product, Payment Link, customer portal
- [ ] Account connected and `paymentLink` set; button turned on
- [ ] Free Brevo account and verified from-address
- [ ] Repo secrets added; one dry-run of `scripts/send.py`
- [ ] Physical mailing address for the email footer
- [ ] Optional domain, only with a spend yes
- [ ] January bank written before December 31
- [ ] Launch posts, only after checkout is actually open
