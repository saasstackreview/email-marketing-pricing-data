# Email Marketing and CRM Tool Pricing — Verified Dataset

Plan-by-plan pricing for email marketing and CRM tools, read on each vendor's
own pricing or help pages, with the verification date and the verification
status of every single figure attached to the figure itself.

Published by **SaaS Stack Review** — <https://saasstackreview.com/>
Contact: hello@saasstackreview.com
License: **CC BY 4.0** (attribution required, see [LICENSE](LICENSE))

This is the machine-readable form of the pricing database behind
<https://saasstackreview.com/pricing-database/>, the price-change log at
<https://saasstackreview.com/price-change-history/> and the method page at
<https://saasstackreview.com/how-we-verify-pricing/>.

## What is in it

**86 price rows · 63 plans · 16 tools · 4 recorded price-change events**
(snapshot built from the site source after the 2026-12-18 antenna run).

- **Core 14 tools** (`dataset_scope = core_14`, 79 rows): HubSpot, Kit
  (ConvertKit), GetResponse, Mailchimp, ActiveCampaign, Brevo, MailerLite,
  AWeber, Constant Contact, Campaign Monitor, EmailOctopus, beehiiv, Sender
  and Mailjet.
- **Adjacent all-in-one platforms** (`dataset_scope = adjacent_all_in_one`,
  7 rows): Systeme.io and GoHighLevel. These are not email tools and are kept
  in a separate scope so they never pollute an email-tool comparison by
  accident. Their official prices were verified on 2026-12-16 for
  <https://saasstackreview.com/email-tool-vs-all-in-one/>, including
  GoHighLevel's metered usage rates, which sit on top of its plan price.
- One row per **tool × plan × billing** (`free`, `monthly`, `annual`,
  `custom`, `not_stated`), at the starting or included tier the vendor's
  record states. Free-plan caps, contact/subscriber limits, send limits,
  user counts, the official source URL and the check date travel with each
  row.
- A dated, sourced **price-change history** (price rises, new plans, plan
  renames, fee and billing-term changes) plus the **monitoring coverage**
  table, so "no change documented" always comes with the window it refers to.

## Files

| File | Contents |
|---|---|
| `pricing.csv` | The 86 price rows, one per tool × plan × billing. |
| `pricing.json` | The same rows with typed values (`null` for empty), plus dataset metadata, the price-change history and the monitoring coverage. |
| `price-change-history.csv` | 4 recorded events: date observed, date effective where the vendor states one, tool, change type, what changed, official source. |
| `monitoring-coverage.csv` | The 14 monitored tools, since when, and what our log has caught for each. |
| `build_dataset.py` | The extraction script. The dataset is generated from the site source, not hand-typed; the script documents every reconciliation it makes. |
| `UPDATE.md` | How a confirmed antenna change gets into this dataset. |
| `QA.md` | Counts, reconciliation checks against the live site source, and what was left empty and why. |
| `LICENSE` | CC BY 4.0, attribution form, trademark note. |

## How the data is collected

1. **Official pages only.** Every price and limit is read on the vendor's own
   pricing or help pages. Third-party roundups are never the source for a
   price. `source_url` is always the vendor's official page — never an
   affiliate link.
2. **Every figure carries its date.** `verified_date` is the date that row's
   figures were read on the official page. There is no dataset-wide "as of"
   date pretending all rows are equally fresh.
3. **Unverifiable fields stay empty.** Where a vendor does not publish a
   price, or we could not read it, the field is empty (`null` in JSON) and the
   row says so. Nothing is estimated, interpolated or divided into an
   invented equivalent — Brevo's annual prices, for example, stay yearly
   totals (`price_unit = per_year`) instead of becoming made-up monthly
   figures.
4. **Promotions are not budgeted.** List prices are recorded; limited-time
   offers are described in `price_note` where we saw them.
5. **When a vendor's own pages disagree**, we keep the pricing-page figure and
   note the discrepancy in the row until the vendor resolves it. One stated
   exception: Campaign Monitor's starting prices come from the vendor's own
   plan-comparison page, because its pricing-page prices are
   JavaScript-rendered and were not readable (see the rows' `antenna_notes`).
6. **Large moves get re-verified before publication.** A detected change
   larger than 20% is flagged for re-verification, so a misread page does not
   become a published price.
7. **Facts and our own structure only.** No vendor marketing copy is
   reproduced. Prices, caps and limits are facts; the notes are our own
   summaries of what the official pages state.
8. **Specification data, not reviews.** We do not publish hands-on scores.
   Deliverability, support quality and ease of use are not in this dataset.

## Verification dates and update frequency

- First full verification round: **2026-11-29/30** (14 core tools).
- Re-verified **2026-12-11**: HubSpot, MailerLite, EmailOctopus, Sender,
  Brevo.
- Systeme.io and GoHighLevel verified **2026-12-16**.
- **Price antenna, twice a week (Tuesday and Friday):** the official pricing
  page of every tracked tool is re-fetched and diffed against the record.
  The run behind this snapshot was **2026-12-18** — 16 of 16 pages fetched,
  starting and main prices readable for 10 tools, paid prices not readable
  for 6 (see limitations). No confirmed price rise or free-plan reduction
  came out of that run, and the unreadable tools are **not** claimed to be
  unchanged.
- `last_antenna_check` is the antenna date; `verification_status` says what
  that run could and could not establish for the row. A confirmed change is
  entered in the price-change log with its official source, and the dataset
  is regenerated from the site source (see `UPDATE.md`). Prices change
  without notice: confirm on the vendor's page before you buy or publish a
  buying recommendation.

## Known limitations — read this before citing

- **Six tools' paid prices were not re-readable on 2026-12-18** because they
  are JavaScript-rendered: **Kit, Mailchimp, ActiveCampaign, Brevo, Campaign
  Monitor and Sender**. Their rows keep the earlier verified figure and
  `verified_date`, with `verification_status =
  verified_prior_antenna_not_read_2026-12-18`. Treat them as "verified on
  the stated date, not re-confirmed since", not as current.
- **HubSpot Starter is unresolved.** Our record is the $20/seat list price
  verified 2026-12-11; the 2026-12-18 extraction of the official page showed
  only a $7/month display price, with no list price or promotion terms
  visible. Whether a promotion continues or the list price changed needs a
  rendered-page check. The row is marked unresolved rather than quietly
  repriced.
- **AWeber Unlimited ($899/month) is presence-unconfirmed.** The official
  pricing documentation page now lists only Free/Lite/Plus (plus a hold
  package), while other official AWeber pages still mention Unlimited at
  $899 for large lists. Neither "discontinued" nor "current" is asserted.
- **Mailchimp Essentials and Premium starting prices are empty.** They could
  not be verified from the official pages. The 200,000-contact figure in our
  earlier Premium record is also weakly supported by the current comparison
  table, which gives the Premium maximum as a custom plan; the row says so.
- **Partial re-reads are labelled partial.** Examples: MailerLite's and
  EmailOctopus's slider tiers, Mailjet's monthly figures (the page was in
  annual view), GetResponse's free-plan caps, HubSpot's onboarding fees,
  Systeme.io's comparison-table detail and GoHighLevel's usage rates were
  not in the 2026-12-18 extraction. `antenna_notes` states, row by row, what
  was and was not re-read.
- **Pending items are notes, not data.** A few things the antenna saw are
  recorded only in `antenna_notes` until they are confirmed and incorporated
  into the site record: GetResponse labelling its custom tier "Enterprise"
  (our record: MAX) and stating 5 Creator users, Constant Contact's $0.002
  per-send overage rate, and Campaign Monitor's 500-email trial limit.
- **Starting and included tiers, not a full tier matrix.** Most tools price
  by list size. This dataset records the tier the recorded price refers to
  (`contacts_or_subscribers_tier`, empty where our record states none — for
  example Constant Contact's starting contact counts) and keeps higher
  verified tiers in `price_note` where we have them (Kit, EmailOctopus,
  Sender, AWeber). It is not a complete price ladder for every list size, and
  rows are only comparable at the tiers they state.
- **Send limits are not one shape.** Some are fixed monthly volumes, some are
  multiples of your contact tier, some are unlimited, and GoHighLevel's are
  metered. `send_limits` keeps the recorded form instead of forcing a false
  common unit. ActiveCampaign's send limits are empty: our official-page
  record does not state them.
- **USD, taxes not normalized.** Tax and VAT treatment differs by vendor and
  buyer location (some records note it, e.g. Sender prices exclude VAT).
  Regional pricing, currency conversion, nonprofit and other discounts are
  noted where recorded, not applied.
- **Short change log.** Monitoring began 2026-11-29 (Sender and Mailjet:
  2026-11-30). Earlier changes appear only when an official vendor source
  dates them. Four events is a record of what one log has caught in that
  window — not a market-wide rate of price rises.
- **No total-cost claim in a price row.** Onboarding fees, extra-contact
  blocks, usage wallets, add-ons and migration work are in the notes where
  verified. A plan price alone is rarely the bill.

## How to cite

Attribution with a link is required by the license, and the verification date
is what makes the figure honest. Suggested form:

> Pricing data: SaaS Stack Review (https://saasstackreview.com/), verified on
> official vendor pages, 2026-11-29 to 2026-12-16, antenna check 2026-12-18.

For a single figure, cite its own date and link the page it came from, e.g.:

> Sender Standard $9/month at up to 500 subscribers — SaaS Stack Review
> pricing database (https://saasstackreview.com/pricing-database/sender/),
> verified 2026-12-11.

If you republish the dataset or a derivative, keep the attribution, the
license notice, and a note of what you changed. If a vendor page disagrees
with a row here, tell us at hello@saasstackreview.com with the official page
and we will re-check it.

## Affiliate disclosure

SaaS Stack Review is reader-supported. As of December 2026, the site's links
to beehiiv, EmailOctopus, AWeber, Systeme.io and GoHighLevel are affiliate
links; Systeme.io pays 60% lifetime commissions and GoHighLevel 40%
recurring commissions on sales made through those links. Links to the other
tools covered go to the vendor's official site with no commission. The
current list is at <https://saasstackreview.com/disclosure/>.

Commissions are not an input to this dataset. Whether or not a tool has an
affiliate program, its prices are recorded the same way: as published on the
official page, with the check date, and with the gaps left visible. No
`source_url` in this dataset is an affiliate link, and no tool paid for
inclusion, placement or a figure.

## License

The compilation — selection, structure, verification status and notes — is
licensed **CC BY 4.0**: <https://creativecommons.org/licenses/by/4.0/>.
Use it commercially, adapt it, redistribute it, with attribution to SaaS
Stack Review and a link to <https://saasstackreview.com/>. See
[LICENSE](LICENSE). Vendor and product names are trademarks of their owners;
their use here is descriptive and implies no endorsement.

## Column definitions (`pricing.csv` / `pricing.json` records)

| Column | Definition |
|---|---|
| `tool` | Tool name as recorded on the site (e.g. `Kit (ConvertKit)`). |
| `tool_slug` | Stable slug; the site record is `https://saasstackreview.com/pricing-database/<tool_slug>/` for core tools. |
| `dataset_scope` | `core_14` (the pricing database) or `adjacent_all_in_one` (Systeme.io, GoHighLevel). |
| `plan` | Plan name in our site record. Pending renames are in `antenna_notes`, not silently applied. |
| `billing` | `free`, `monthly`, `annual`, `custom` (quote only), `not_stated` (price unverified, left empty). |
| `price_usd` | Recorded price in USD. Empty for custom and unverified prices. Never estimated. |
| `price_unit` | `per_month`, `per_seat_per_month` (HubSpot Starter), or `per_year` (Brevo annual totals). Read it with `billing`: `annual` + `per_month` is a monthly figure billed annually. |
| `currency` | Always `USD`. |
| `pricing_model` | What the price scales with (subscriber tier, email volume, seats, sub-accounts, …). |
| `contacts_or_subscribers_tier` | Contact/subscriber count the recorded price or cap refers to, only where the site record states one explicitly. Empty otherwise; see the text field for storage vs. included contacts. |
| `contacts_or_subscribers` | Contact/subscriber terms as recorded, including included amounts and extra-block prices. |
| `send_limits` | Send terms as recorded: fixed volume, multiple of tier, unlimited, or metered. Empty where our record states none. |
| `users` | Seats/users as recorded. Empty where not recorded. |
| `free_plan_available` | Whether the tool has a free plan in our record (`true`/`false`). Trials are not free plans. |
| `free_plan_caps` | Tool-level free-plan caps, or the no-free-plan/trial terms. Repeated on each of the tool's rows so a row stands alone. |
| `source_url` | The vendor's official pricing (or pricing documentation) page. Never an affiliate link. |
| `verified_date` | Date this row's figures were read on the official page. |
| `last_antenna_check` | Date of the antenna run behind `verification_status` (2026-12-18 in this snapshot). |
| `verification_status` | See below. |
| `antenna_notes` | What the antenna run re-read, could not read, or left pending for this row. |
| `tool_billing_notes` | Tool-level billing terms: annual discounts, nonprofit discounts, VAT, tier-change and overage behaviour, usage wallets. |
| `price_note` | Plan-level price detail as recorded on the site, including higher verified tiers, onboarding fees and promotions. |
| `notes` | Plan notes as recorded (caps and inclusions that affect cost). |

### `verification_status` values

| Value | Meaning |
|---|---|
| `verified_antenna_reconfirmed_2026-12-18` | Verified on `verified_date`, and the 2026-12-18 antenna extraction re-read the figure and it matched. |
| `verified_antenna_partially_reconfirmed_2026-12-18` | The main figure re-read and matched; some recorded detail (fees, tiers, user counts, usage rates) was not in the extraction. |
| `verified_prior_antenna_not_read_2026-12-18` | Verified on `verified_date`; the antenna could not read the figure (JavaScript rendering, slider, or billing-view). Not a claim that it is unchanged. |
| `verified_prior_antenna_unresolved_2026-12-18` | The antenna saw something that does not settle the figure (HubSpot Starter display price). Earlier verified figure kept, flagged. |
| `verified_prior_presence_unconfirmed_2026-12-18` | The plan itself could not be confirmed as current or discontinued (AWeber Unlimited). |
| `custom_quote_no_public_price` | Quote or sales contact only; no public price exists in our record. |
| `price_unverified_left_empty` | A price presumably exists but we could not verify it from official pages, so it is empty. |

### `price-change-history.csv`

`date_observed` (when we detected it on an official page), `date_effective`
(only where the vendor states one), `tool`, `change_type`, `change` (what
changed, in our words, with the figures), `source` (official page and check
date), `log_url`.

### `monitoring-coverage.csv`

`tool`, `monitored_since`, `recorded_events_in_our_log`, `log_url`.

---

SaaS Stack Review · <https://saasstackreview.com/> · hello@saasstackreview.com
