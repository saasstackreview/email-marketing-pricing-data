# Email Marketing and CRM Tool Pricing — Verified Dataset

Plan-by-plan email marketing and CRM pricing as an open dataset — CSV and
JSON, free to use commercially under CC BY 4.0. Every price, free-plan
limit, contact cap and send limit was read on the vendor's own pricing or
help pages, and every row carries its official source URL, the date it was
verified, and how far the latest re-check actually got. Rows we could not
re-read say so; nothing is estimated to fill a table.

Official pricing pages are re-fetched and diffed twice a week (Tuesday and
Friday). This dataset is regenerated whenever a confirmed change lands, and
whenever a check moves a row's verification status — see
[UPDATE.md](UPDATE.md). A quiet week therefore means "no confirmed change",
not "nobody looked", and the check dates in the rows are the evidence.

Published by **SaaS Stack Review** — <https://saasstackreview.com/>
Contact: hello@saasstackreview.com
License: **CC BY 4.0** (attribution required, see [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md))

This is the machine-readable form of the pricing database behind
<https://saasstackreview.com/pricing-database/>, the price-change log at
<https://saasstackreview.com/price-change-history/> and the method page at
<https://saasstackreview.com/how-we-verify-pricing/>.

## Download and use it

No account, no key, no email gate:

- `pricing.csv` — <https://raw.githubusercontent.com/saasstackreview/email-marketing-pricing-data/main/pricing.csv>
- `pricing.json` — <https://raw.githubusercontent.com/saasstackreview/email-marketing-pricing-data/main/pricing.json>
- `price-change-history.csv` — <https://raw.githubusercontent.com/saasstackreview/email-marketing-pricing-data/main/price-change-history.csv>

```python
import pandas as pd

pricing = pd.read_csv(
    "https://raw.githubusercontent.com/saasstackreview/"
    "email-marketing-pricing-data/main/pricing.csv"
)

# Mailchimp pricing, plan by plan, with the date each figure was verified
mailchimp = pricing[pricing.tool_slug == "mailchimp"][
    ["plan", "billing", "price_usd", "contacts_or_subscribers_tier",
     "verified_date", "verification_status", "source_url"]
]

# Free-plan limits across every tool in the set
free_plans = pricing.drop_duplicates("tool_slug")[
    ["tool", "free_plan_available", "free_plan_caps"]
]
```

Two rules keep the numbers true downstream: read `price_usd` together with
`billing`, `price_unit` and the tier the row states, and keep
`verified_date` and `verification_status` attached to any figure you
republish. An empty price means the vendor does not publish one, or we
could not read it — never zero, and never an invitation to interpolate.
Dated snapshots are also published as
[releases](https://github.com/saasstackreview/email-marketing-pricing-data/releases)
if you need a fixed version to cite.

## What is in it

**114 price rows · 63 plans · 16 tools · 4 recorded log events**
(snapshot 2026-12-20: the 2026-12-18 antenna run plus a 2026-12-20
rendered-page / official-file follow-up).

- **Core 14 tools** (`dataset_scope = core_14`), each with its full record —
  plans, limits, source and check date — on the site:
  [HubSpot](https://saasstackreview.com/pricing-database/hubspot/),
  [Kit (ConvertKit)](https://saasstackreview.com/pricing-database/kit/),
  [GetResponse](https://saasstackreview.com/pricing-database/getresponse/),
  [Mailchimp](https://saasstackreview.com/pricing-database/mailchimp/),
  [ActiveCampaign](https://saasstackreview.com/pricing-database/activecampaign/),
  [Brevo](https://saasstackreview.com/pricing-database/brevo/),
  [MailerLite](https://saasstackreview.com/pricing-database/mailerlite/),
  [AWeber](https://saasstackreview.com/pricing-database/aweber/),
  [Constant Contact](https://saasstackreview.com/pricing-database/constant-contact/),
  [Campaign Monitor](https://saasstackreview.com/pricing-database/campaign-monitor/),
  [EmailOctopus](https://saasstackreview.com/pricing-database/emailoctopus/),
  [beehiiv](https://saasstackreview.com/pricing-database/beehiiv/),
  [Sender](https://saasstackreview.com/pricing-database/sender/) and
  [Mailjet](https://saasstackreview.com/pricing-database/mailjet/).
- **Adjacent all-in-one platforms** (`dataset_scope = adjacent_all_in_one`,
  7 rows): Systeme.io and GoHighLevel. These are not email tools and are kept
  in a separate scope so they never pollute an email-tool comparison by
  accident. Their official prices were verified on 2026-12-16 for
  <https://saasstackreview.com/email-tool-vs-all-in-one/>, including
  GoHighLevel's metered usage rates, which sit on top of its plan price.
- One row per **tool × plan × billing × band** (`free`, `monthly`, `annual`,
  `custom`, `not_stated`). Most plans have the starting or included band
  only; Kit, Sender and Campaign Monitor also carry the additional
  subscriber bands re-read on 2026-12-20 (26 rows), because those were read
  directly rather than inferred. It is still not a full tier matrix. Free-plan caps, contact/subscriber limits, send limits,
  user counts, the official source URL and the check date travel with each
  row.
- A dated, sourced **price-change history** (price rises, new plans, plan
  renames, fee and billing-term changes) plus the **monitoring coverage**
  table, so "no change documented" always comes with the window it refers to.

## What you can answer with it

- What a plan costs at the contact or subscriber tier the vendor actually
  states, on monthly and annual billing, without a promotional price mixed in.
- How free-plan limits compare — contacts, sends, users, branding — and
  which tools have no free plan at all, only a trial.
- Where the pricing model changes the answer: per contact, per email sent,
  per seat, or metered usage on top of a plan price.
- What has changed since monitoring began on 2026-11-29, from the dated
  price-change history — including one correction of our own record,
  labelled as such.

What it will not answer: a price at a tier no official page stated, a
deliverability or ease-of-use ranking, or a total bill from a plan price
alone. The limitations section below is specific about each gap.

## Files

| File | Contents |
|---|---|
| `pricing.csv` | The 114 price rows, one per tool × plan × billing × band. |
| `pricing.json` | The same rows with typed values (`null` for empty), plus dataset metadata, the price-change history and the monitoring coverage. |
| `price-change-history.csv` | 4 recorded events: date observed, date effective where the vendor states one, tool, change type, what changed, official source. |
| `monitoring-coverage.csv` | The 14 monitored tools, since when, and what our log has caught for each. |
| `build_dataset.py` | The extraction script. The dataset is generated from the site source, not hand-typed; the script documents every reconciliation it makes. |
| `UPDATE.md` | How a confirmed antenna change gets into this dataset. |
| `QA.md` | Counts, reconciliation checks against the live site source, and what was left empty and why. |
| `LICENSE` | CC BY 4.0 legal code. |
| `NOTICE.md` | What is licensed, attribution form, trademark note, no warranty. |
| `CITATION.cff` | Machine-readable citation metadata. |

## What changed in the 2026-12-20 snapshot

The six JavaScript-rendered price sets the 2026-12-18 text antenna could not
read — Kit, Mailchimp, ActiveCampaign, Brevo, Campaign Monitor and Sender —
were re-read on 2026-12-20 in rendered-page or official-file checks (logged
out, viewed from Japan, USD selected where a currency switch was offered),
along with HubSpot Starter's list price and AWeber's and GetResponse's plan
display. **No confirmed vendor price change came out of it.** What did come
out, labelled as exactly what it is:

- **A correction of our own record (Kit).** Our earlier log entry recording a
  Kit Commerce fee change to 0.6% + card processing was wrong. The selling
  fee on Kit's official pages is 3.5% + $0.30 per transaction on all plans
  (Paid Recommendations 23.5%), and we have no vendor-dated evidence of a fee
  change. Kit's paid bands at 1,000 / 3,000 / 5,000 / 10,000 subscribers are
  now rows — including Creator $89/month at 5,000 ($75 billed yearly), which
  we had removed on 2026-12-19 for having no source and have now read on the
  official page.
- **A current-display update, not a price rise (Campaign Monitor).** 0-500
  subscribers: Lite $13 / Essentials $31 / Premier $171 monthly, replacing
  our earlier $12 / $29 / $159 from the vendor's plan-comparison page. The
  earlier record's date, region and terms were not fixed tightly enough to
  call the difference a confirmed change, so there is no change-log entry.
  Essentials annual $22.45 was shown with an extra 20% off promotion and is
  flagged promotional.
- **Regional pricing kept separate (Mailchimp).** Paid rows now carry the
  official-guide figures — Essentials $13, Standard $20, Premium $350 — with
  the region not stated, as one consistent reference and not as a confirmed
  US price. From Japan, after switching the display from JPY to USD, the
  pricing page showed $7.99 / $11.68 at 500 contacts and $233.54 at 10,000;
  those regional figures sit in the price notes and are never mixed into
  comparisons.
- **Not shown is not discontinued (three displays).** Brevo Enterprise showed
  "Custom price" with no starting figure (our earlier $2,499 is gone);
  AWeber's pricing page showed no Unlimited card even at the largest band
  (the old $899 is no longer a current price); GetResponse showed no free
  plan, only a 14-day trial. Each keeps a row with no price and a status that
  says so. ActiveCampaign showed annual billing only, so it has no monthly
  rows. HubSpot Starter's $7 turned out to be a limited-time offer beside a
  $20/seat list price.
- **Sender bands** at 1,000 / 2,500 / 5,000 / 10,000 subscribers from its
  official pricing file (Standard $39 at 5,000, $69 at 10,000; Professional
  $79 / $127). Annual rows exist only where the file states a figure.

Rows the follow-up did not touch keep their 2026-12-18 status and check date.
86 rows became 114 mostly because verified bands are now rows, not because
26 prices changed.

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
   invented equivalent — Sender's 5,000 / 10,000 annual prices, for example,
   are not computed from its 20% annual discount, because the official file
   does not state them.
4. **Promotions are not budgeted.** List prices are recorded; limited-time
   offers are described in `price_note` where we saw them.
5. **When a vendor's own pages disagree**, we keep the pricing-page figure and
   note the discrepancy in the row until the vendor resolves it. One stated
   exception: Mailchimp's paid figures come from the vendor's official guide
   (region not stated), because the pricing page viewed from Japan shows
   regional prices; the regional display is recorded separately in the rows.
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
- Re-verified **2026-12-11**: HubSpot, MailerLite, EmailOctopus (Sender and
  Brevo were re-read again on 2026-12-20).
- Systeme.io and GoHighLevel verified **2026-12-16**.
- **Price antenna, twice a week (Tuesday and Friday):** the official pricing
  page of every tracked tool is re-fetched and diffed against the record.
  The 2026-12-18 run fetched 16 of 16 pages and could not read paid prices
  for 6 JavaScript-rendered pages; those six, plus HubSpot Starter and the
  AWeber / GetResponse plan display, were re-read on **2026-12-20** in
  rendered-page or official-file checks. No confirmed vendor price change
  came out of either run (see the snapshot note above for what did).
- `last_antenna_check` is the antenna date; `verification_status` says what
  that run could and could not establish for the row. A confirmed change is
  entered in the price-change log with its official source, and the dataset
  is regenerated from the site source (see `UPDATE.md`). Prices change
  without notice: confirm on the vendor's page before you buy or publish a
  buying recommendation.

## Known limitations — read this before citing

- **Rendered checks were viewed from Japan.** The 2026-12-20 checks were
  logged out, from Japan, with USD selected where offered. Some vendors show
  regional prices (Mailchimp demonstrably does; Brevo first showed JPY), so a
  figure read that day may differ from a US display. Where that applies, the
  row says so; Mailchimp's paid rows use official-guide figures with the
  region not stated, and the Japan USD display is kept separate in the notes.
- **Not-shown plans have no price, on purpose.** AWeber Unlimited and
  GetResponse Free were not shown on the official pricing pages on
  2026-12-20, and Brevo Enterprise showed "Custom price" with no figure.
  Neither "discontinued" nor "current at the old price" is asserted.
- **Seven rows were still not re-read on 2026-12-18 and were not in the
  2026-12-20 follow-up**: HubSpot Professional monthly ($890), MailerLite's
  annual equivalents, EmailOctopus Pro monthly, and Mailjet's monthly
  figures (the page was in annual view). They keep their earlier verified
  figure and date and are not claimed to be unchanged.
- **One annual figure is promotional.** Campaign Monitor Essentials
  $22.45/month billed annually was shown with an extra 20% off promotion.
- **Partial re-reads are labelled partial.** Examples: Kit's and Brevo's
  free caps, AWeber's starting prices, GetResponse Creator's price,
  HubSpot's onboarding fees, Systeme.io's comparison-table detail and
  GoHighLevel's usage rates were not re-read in the latest check of their
  tool. `antenna_notes` states, row by row, what was and was not re-read.
- **Pending items are notes, not data.** Constant Contact's $0.002 per-send
  overage rate, seen on 2026-12-18, is still only in `antenna_notes` until it
  is incorporated into the site record.
- **Verified bands, not a full tier matrix.** Most tools price by list size.
  Kit, Sender and Campaign Monitor carry the bands re-read on 2026-12-20 as
  rows; older bands (EmailOctopus, AWeber) stay in `price_note`, and
  `contacts_or_subscribers_tier` is empty where our record states none (for
  example Constant Contact's starting contact counts). Rows are only
  comparable at the tiers they state, and a missing band is not a price of
  zero or an invitation to interpolate.
- **Send limits are not one shape.** Some are fixed monthly volumes, some are
  multiples of your contact tier, some are unlimited, and GoHighLevel's are
  metered. `send_limits` keeps the recorded form instead of forcing a false
  common unit. ActiveCampaign's multiples (10x / 10x / 12x / 15x) were read
  on 2026-12-20.
- **USD, taxes not normalized.** Tax and VAT treatment differs by vendor and
  buyer location (some records note it, e.g. Sender prices exclude VAT).
  Regional pricing, currency conversion, nonprofit and other discounts are
  noted where recorded, not applied.
- **Short change log.** Monitoring began 2026-11-29 (Sender and Mailjet:
  2026-11-30). Earlier changes appear only when an official vendor source
  dates them. Four events is a record of what one log has caught in that
  window — not a market-wide rate of price rises. One of the four events is
  a correction of our own record, not a vendor change.
- **No total-cost claim in a price row.** Onboarding fees, extra-contact
  blocks, usage wallets, add-ons and migration work are in the notes where
  verified. A plan price alone is rarely the bill.

## How to cite

Attribution with a link is required by the license, and the verification date
is what makes the figure honest. Suggested form:

> Pricing data: SaaS Stack Review (https://saasstackreview.com/), verified on
> official vendor pages, 2026-11-29 to 2026-12-20, snapshot 2026-12-20.

For a single figure, cite its own date and link the page it came from, e.g.:

> Sender Standard $9/month at up to 500 subscribers — SaaS Stack Review
> pricing database (https://saasstackreview.com/pricing-database/sender/),
> verified 2026-12-20.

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
[LICENSE](LICENSE) and [NOTICE.md](NOTICE.md). Vendor and product names are trademarks of their owners;
their use here is descriptive and implies no endorsement.

## Column definitions (`pricing.csv` / `pricing.json` records)

| Column | Definition |
|---|---|
| `tool` | Tool name as recorded on the site (e.g. `Kit (ConvertKit)`). |
| `tool_slug` | Stable slug; the site record is `https://saasstackreview.com/pricing-database/<tool_slug>/` for core tools. |
| `dataset_scope` | `core_14` (the pricing database) or `adjacent_all_in_one` (Systeme.io, GoHighLevel). |
| `plan` | Plan name in our site record. Pending renames are in `antenna_notes`, not silently applied. |
| `billing` | `free`, `monthly`, `annual`, `custom` (quote only), `not_stated` (no price shown, left empty). |
| `price_usd` | Recorded price in USD. Empty for custom and unverified prices. Never estimated. |
| `price_unit` | `per_month` or `per_seat_per_month` (HubSpot Starter). The 2026-12-18 snapshot's Brevo `per_year` totals were replaced by stated monthly equivalents. Read it with `billing`: `annual` + `per_month` is a monthly figure billed annually. |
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
| `last_antenna_check` | Date of the antenna run behind `verification_status` (per row: 2026-12-18 or 2026-12-20 in this snapshot). |
| `verification_status` | See below. |
| `antenna_notes` | What the antenna run re-read, could not read, or left pending for this row. |
| `tool_billing_notes` | Tool-level billing terms: annual discounts, nonprofit discounts, VAT, tier-change and overage behaviour, usage wallets. |
| `price_note` | Plan-level price detail as recorded on the site, including higher verified tiers, onboarding fees and promotions. |
| `notes` | Plan notes as recorded (caps and inclusions that affect cost). |

### `verification_status` values

| Value | Meaning |
|---|---|
| `verified_rendered_page_or_official_file_2026-12-20` | Re-read on 2026-12-20 in a rendered-page check (logged out, from Japan, USD where offered) or the vendor's official pricing file. |
| `verified_official_guide_region_not_stated_2026-12-20` | Mailchimp paid figures from the official guide, region not stated; the regional Japan display is in the price note, kept separate. |
| `verified_partially_reconfirmed_2026-12-20` | Part of the row was re-checked on 2026-12-20 (display, users, send multiples); the price itself rests on the earlier check stated in the note. |
| `not_shown_on_pricing_page_2026-12-20` | The plan was not shown on the official pricing page that day. No price asserted; not a discontinuation claim. |
| `verified_antenna_reconfirmed_2026-12-18` | Verified on `verified_date`, and the 2026-12-18 antenna extraction re-read the figure and it matched. |
| `verified_antenna_partially_reconfirmed_2026-12-18` | The main figure re-read and matched; some recorded detail was not in the extraction. |
| `verified_prior_antenna_not_read_2026-12-18` | Verified on `verified_date`; the antenna could not read the figure and the 2026-12-20 follow-up did not cover it. Not a claim that it is unchanged. |
| `custom_quote_no_public_price` | Quote, sales contact or "custom price" only; no public figure in our record. |

### `price-change-history.csv`

`date_observed` (when we detected it on an official page), `date_effective`
(only where the vendor states one), `tool`, `change_type`, `change` (what
changed, in our words, with the figures), `source` (official page and check
date), `log_url`.

### `monitoring-coverage.csv`

`tool`, `monitored_since`, `recorded_events_in_our_log`, `log_url`.

---

SaaS Stack Review · <https://saasstackreview.com/> · hello@saasstackreview.com
