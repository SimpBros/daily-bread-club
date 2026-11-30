# Sending plan (free tools only)

Goal: deliver one short email each morning to people who pay $1/month, without a paid email plan and without putting member addresses in this public repository.

## Recommended setup

**Stripe is the member list. GitHub Actions is the clock. Brevo is the sender.**

1. A dedicated, free Stripe account named Daily Bread Club holds the $1/month subscription. The customer email on each active subscription is the address we send to. There is no second list to keep in sync, and nothing is committed to this repo.
2. `.github/workflows/send.yml` runs daily at 12:00 UTC (6:00 a.m. America/Chicago in winter; 7:00 a.m. during daylight saving). `scripts/send.py` loads today’s entry from `content/december-2026.json`, lists active subscriptions, and sends one email per member.
3. **Brevo** (free plan) is the recommended sender: up to 300 emails per day, no credit card required (limits checked November 2026). That covers about 300 members before a paid plan is needed.
4. The workflow already no-ops if secrets are missing, so it is safe to leave on.

The join button stays **Opens soon** until the Stripe account, product, and Payment Link exist. Do not create a paid account or spend anything to turn this on.

## Options compared

| Option | Free limit (as of Nov 2026) | Fit for a daily email | What Nate would need |
| --- | --- | --- | --- |
| **Brevo (recommended)** | 300 emails/day, no published monthly cap, credit card not required | About 300 daily members | A free Brevo account, a verified from-address (a verified domain is better), and repo secret `BREVO_API_KEY` |
| **Resend** | 100 emails/day and 3,000/month; 3 verified domains | About 100 daily members | A free Resend account, a verified sending domain, and repo secret `RESEND_API_KEY`. The script supports this if Brevo is not set. |
| **MailerLite** | 250 subscribers and 2,500 emails/month | A daily send hits the cap at about 80 members | A free MailerLite account and a visual campaign or automation. Easier if someone wants a drag-and-drop editor and expects a very small start; tighter ceiling than Brevo. |

Other free SMTP tiers exist (Mailjet, Mailgun, and similar). They do not beat Brevo’s daily cap for this use, so they are backups, not the plan.

A webhook from Stripe (for example `customer.subscription.created`) is optional later if we ever move the list into Brevo contacts. It is not required for the recommended path, because each morning’s job reads live subscription status from Stripe. Cancellations then take effect on the next send without a second sync.

## Accounts and secrets (all free)

On the **Daily Bread Club** Stripe account, once it exists:

- Product: “Daily Bread Club membership”, recurring $1 USD / month
- Payment Link or Checkout, redirect to `https://simpbros.github.io/daily-bread-club/thanks.html`
- Customer portal enabled, so people can cancel themselves
- Statement descriptor something like `DAILY BREAD CLUB`
- Restricted key with permission only to **read** subscriptions and customers

Repo secrets to add later (never commit them):

- `STRIPE_KEY`
- `STRIPE_PRICE_ID`
- `BREVO_API_KEY` (or `RESEND_API_KEY`)
- `FROM_EMAIL`
- `FROM_NAME` (optional; defaults to Daily Bread Club)
- `PORTAL_URL` (optional)
- `MAILING_ADDRESS` — a physical mailing address in the email footer, required for U.S. commercial email (CAN-SPAM)

The public site never needs those secrets. Only `site/config.js` `paymentLink` (and later `portalUrl` / `contact`) has to be filled in to take the button off **Opens soon**.

## Domain and deliverability

The site can stay on `simpbros.github.io/daily-bread-club/` at no cost. A custom domain (about $12 a year, if someone chooses to buy one later) helps both the public URL and email authentication (SPF, DKIM, DMARC). Until then, Brevo can start from a verified email address, with weaker inbox placement than a domain they control.

## What this plan deliberately does not do

- It does not create a paid email or hosting account.
- It does not store member emails in this public repo or print them in Actions logs (addresses are redacted).
- It does not send any mail until the secrets above are in place.
