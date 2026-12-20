# QA — snapshot 2026-12-20

Built by `build_dataset.py` from the SaaS Stack Review site source
(<https://saasstackreview.com/>): the 14-tool pricing database record, the
Systeme.io / GoHighLevel plan tables on the all-in-one comparison page, and
the price-change history page. No price in this dataset was hand-typed into a
CSV, and no price was estimated.

This snapshot adds the 2026-12-20 rendered-page / official-file follow-up
(logged out, viewed from Japan, USD selected where a currency switch was
offered) to the 2026-12-18 text-antenna run. The six JavaScript-rendered
price sets that were not readable on 2026-12-18 are re-read; **no confirmed
vendor price change came out of the follow-up** — see the README snapshot
note for the correction, the current-display update, the regional prices and
the three not-shown displays, each labelled as what it is.

## Counts

| Item | Count |
|---|---|
| Price rows (`pricing.csv`, excluding header) | 114 |
| Core rows / adjacent all-in-one rows | 107 / 7 |
| Additional verified band rows (Kit 12, Sender 11, Campaign Monitor 3) | 26 |
| Tools (core / total) | 14 / 16 |
| Plans (tool × plan) | 63 |
| Billing: free / monthly / annual / custom / not_stated | 11 / 52 / 41 / 8 / 2 |
| Price-change log events | 4 (one is a correction of our own record) |
| Monitoring-coverage rows | 14 |
| Columns in `pricing.csv` | 23 |

86 rows in the 2026-12-18 snapshot became 114 mostly because verified
subscriber bands are now rows, not because 26 prices changed.

Rows by `verified_date`: 2026-11-29 → 24, 2026-11-30 → 8 (Mailjet),
2026-12-11 → 15 (HubSpot, MailerLite, EmailOctopus), 2026-12-16 → 7
(Systeme.io, GoHighLevel), 2026-12-20 → 60. `last_antenna_check` is per row:
2026-12-20 → 66, 2026-12-18 → 48. A row the follow-up did not touch never
claims the later date.

## Verification status breakdown

| Status | Rows |
|---|---|
| `verified_rendered_page_or_official_file_2026-12-20` | 51 |
| `verified_official_guide_region_not_stated_2026-12-20` | 3 (Mailchimp paid) |
| `verified_partially_reconfirmed_2026-12-20` | 7 |
| `not_shown_on_pricing_page_2026-12-20` | 2 (AWeber Unlimited, GetResponse Free) |
| `verified_antenna_reconfirmed_2026-12-18` | 21 |
| `verified_antenna_partially_reconfirmed_2026-12-18` | 15 |
| `verified_prior_antenna_not_read_2026-12-18` | 7 |
| `custom_quote_no_public_price` | 8 |

The 7 not-read rows are what is left of the 2026-12-18 backlog: HubSpot
Professional monthly ($890), MailerLite's two annual equivalents,
EmailOctopus Pro monthly, and Mailjet's three monthly figures (the page was
in annual view). None of them is described anywhere as unchanged. The six
JavaScript-rendered price sets, HubSpot Starter's $7 display (a limited-time
offer beside a $20/seat list price), AWeber Unlimited and GetResponse's
naming and free plan are settled, in the terms the README states.

## Reconciliation against the site source

Checks run on the generated files, not on the script's intentions:

1. **Database record vs. dataset.** Every core starting-band price (81 rows,
   empty prices included) was compared with the corresponding numeric field
   in the site's pricing database record. Result: **one difference, and it is
   the documented one** — HubSpot Professional monthly billing is $890 in the
   dataset, because the site record stores the $800 annual-billing figure in
   both numeric fields and states "$890/month on monthly billing" in its
   price note. The build asserts that wording before applying the figure.
2. **Other documented reconciliations** (asserted at build time, listed in
   the script header): HubSpot Enterprise emits no monthly row (annual
   billing only); the 26 additional band rows (Kit 3,000/5,000/10,000,
   Sender 1,000/2,500/5,000/10,000, Campaign Monitor 501-2,500) are asserted
   fragment by fragment against the site price notes, with annual rows only
   where a figure is stated — Sender's 5,000/10,000 annual prices are not
   computed from its 20% discount. The Brevo yearly-total reconciliation of
   the previous snapshot is retired: the rendered page states monthly
   equivalents billed yearly ($8.08 / $16.17 / $449.08) directly.
   ActiveCampaign has no monthly rows (annual billing only was shown);
   AWeber Unlimited and GetResponse Free are `not_stated` rows with no price.
3. **Site pages vs. dataset.** Every non-zero core price (87 rows) was
   searched for, as a formatted price string, on that tool's
   `pricing-database/<slug>/` page in the site source. **87 of 87 present,
   0 missing** — including the $890 HubSpot figure and every band row.
   Systeme.io and GoHighLevel rows are parsed directly out of the comparison
   page's plan tables, and the build asserts that the page still states the
   2026-12-16 verification date, the usage rates it quotes, and the
   annual-billing terms.
4. **History and coverage** are parsed from the price-change history page
   (4 timeline events, 14 coverage rows; the site's icon letter is stripped
   from tool names); the build fails if the coverage table is not 14 tools.
   The Kit event is the 2026-12-20 correction of our own fee record, stated
   as such, not a vendor change.
5. **Keys and links.** 0 duplicate tool × plan × billing × band keys. Every
   `source_url` is an `https://` vendor page (16 official pages); **0
   affiliate or redirect links** appear as sources, and `/go/` appears
   nowhere in the data files.
6. **Site counts.** The 114-row count and 2026-12-20 snapshot date were put
   on the home page stat, the pricing-database stat, how-we-verify-pricing
   and About in the same pass; Terms deliberately carries no count.

## File validity

- `pricing.csv`: 115 lines including the header, 23 columns, 0 ragged rows.
- `price-change-history.csv`: 5 lines, 7 columns, 0 ragged rows.
- `monitoring-coverage.csv`: 15 lines, 4 columns, 0 ragged rows.
- `pricing.json`: parses; 114 records, 4 history events, 14 coverage rows,
  plus metadata (publisher, license, attribution, sources, snapshot and run
  dates).
- **CSV vs. JSON: 0 field mismatches** across all 114 rows × 23 fields, with
  empty CSV fields mapping to JSON `null`, prices and tiers numeric, and
  `free_plan_available` boolean.
- UTF-8, LF line endings, prices written to two decimals in CSV.

## Publisher identity check

The whole folder was searched against a private term list that is kept
outside the dataset — personal names in both scripts, name-derived slugs and
handles, and non-brand mail addresses. **0 matches in every file.** The only
publisher identifiers present are SaaS Stack Review, `saasstackreview`,
hello@saasstackreview.com and https://saasstackreview.com/. The term list
itself is deliberately not reproduced here, in the script, or in any report;
`UPDATE.md` describes how to repeat the check.

## Empty fields, and why they are empty

| Field | Empty rows | Reason |
|---|---|---|
| `price_usd` / `price_unit` | 10 | 8 custom/quote plans (GetResponse Enterprise (MAX), Brevo Enterprise, MailerLite Enterprise, Campaign Monitor Enterprise, EmailOctopus Custom, beehiiv Enterprise, Sender Enterprise, Mailjet Custom) and 2 plans not shown on the pricing page on 2026-12-20 (AWeber Unlimited, GetResponse Free). |
| `contacts_or_subscribers_tier` | 29 | Our record states no explicit tier for the recorded price (unlimited contacts, volume-priced plans, Constant Contact starting counts, custom plans, the not-shown GetResponse Free). |
| `send_limits` | 1 | AWeber Unlimited, not shown. ActiveCampaign's multiples were read on 2026-12-20. |
| `users` | 36 | Not recorded on the official pages we read, or priced per seat. |
| `price_note` | 10 | Free plans with no price detail beyond their caps. |

No empty field was filled from a third-party site, a search result, a
discount percentage applied backwards, or a neighbouring tier.

## Known open items carried into this snapshot

- Seven rows still not re-read (above), plus partial re-reads: Kit's and
  Brevo's free caps, AWeber's starting prices, GetResponse Creator's price,
  HubSpot's onboarding fees, GoHighLevel's usage rates.
- Rendered checks were viewed from Japan; Mailchimp's regional display is
  documented, and other vendors' US displays may differ from what we read.
- Pending incorporation, in `antenna_notes` only: Constant Contact's $0.002
  per-send overage.
- Campaign Monitor Essentials annual $22.45 is promotional (extra 20% off).
- The change log is short because monitoring began 2026-11-29. Four events,
  one of them our own correction, is the honest count.

See `README.md` for the limitations in full and `UPDATE.md` for how a
confirmed change gets in.
