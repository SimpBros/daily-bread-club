# Daily Bread Club

A $1-a-month morning email: one short Bible verse from the Berean Standard Bible (BSB) and one original sentence of encouragement. Cancel anytime.

Live: https://simpbros.github.io/daily-bread-club/

This is a small paid digital subscription. It is not a donation, a church, or a ministry.

## What’s in this repo

- `site/` — the GitHub Pages site (landing, free preview, terms, privacy)
- `content/december-2026.json` and `.csv` — the 31-day December 2026 starter bank
- `scripts/send.py` — morning send job (no-ops until secrets exist)
- `.github/workflows/pages.yml` — deploys `site/` to GitHub Pages
- `.github/workflows/send.yml` — weekday-and-weekend cron at 12:00 UTC (6:00 a.m. America/Chicago in winter)
- `SEND-PLAN.md` — free sending options and the recommended setup
- `LAUNCH.md` — remaining steps before membership can open
- `drafts/launch-posts.md` — five draft posts, not published

Scripture in the bank was copied verbatim from the official BSB text at https://bereanbible.com/bsb.txt (public domain) and verified against that file. Encouragement lines are original and are not Scripture.

## How membership will work (once checkout is on)

1. A member starts a $1/month subscription through a Stripe Payment Link on a **new, standalone Stripe account** whose statement name is Daily Bread Club. Do not reuse a Stripe account that bills under another business name.
2. Each morning, GitHub Actions lists active subscribers from Stripe and sends that day’s reading. Emails are never stored in this public repository, and the Action log redacts addresses.
3. Members cancel anytime through the Stripe customer portal.
4. Until that Stripe account exists, the site button reads **Opens soon**.

The December bank is the starter. Further months need to be written before December 31, 2026.

Stripe’s fee on a $1 charge is about 2.9% + 30¢, so a single month nets about $0.67.
