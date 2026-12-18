# QA — snapshot after the 2026-12-18 antenna run

Built by `build_dataset.py` from the SaaS Stack Review site source
(<https://saasstackreview.com/>): the 14-tool pricing database record, the
Systeme.io / GoHighLevel plan tables on the all-in-one comparison page, and
the price-change history page. No price in this dataset was hand-typed into a
CSV, and no price was estimated.

## Counts

| Item | Count |
|---|---|
| Price rows (`pricing.csv`, excluding header) | 86 |
| Core rows / adjacent all-in-one rows | 79 / 7 |
| Tools (core / total) | 14 / 16 |
| Plans (tool × plan) | 63 |
| Billing: free / monthly / annual / custom / not_stated | 12 / 36 / 29 / 7 / 2 |
| Price-change events | 4 |
| Monitoring-coverage rows | 14 |
| Columns in `pricing.csv` | 23 |

Rows by `verified_date`: 2026-11-29 → 42, 2026-11-30 → 8 (Mailjet),
2026-12-11 → 29 (HubSpot, Brevo, MailerLite, EmailOctopus, Sender),
2026-12-16 → 7 (Systeme.io, GoHighLevel). `last_antenna_check` is 2026-12-18
on every row; all 16 official pricing pages were fetched in that run.

## Verification status breakdown

| Status | Rows |
|---|---|
| `verified_antenna_reconfirmed_2026-12-18` | 21 |
| `verified_antenna_partially_reconfirmed_2026-12-18` | 22 |
| `verified_prior_antenna_not_read_2026-12-18` | 32 |
| `verified_prior_antenna_unresolved_2026-12-18` | 1 (HubSpot Starter) |
| `verified_prior_presence_unconfirmed_2026-12-18` | 1 (AWeber Unlimited) |
| `custom_quote_no_public_price` | 7 |
| `price_unverified_left_empty` | 2 (Mailchimp Essentials, Premium) |

The 32 not-read rows are mostly the six JavaScript-rendered paid price sets
(Kit 4, Mailchimp Standard 1, ActiveCampaign 5, Brevo 7, Campaign Monitor 3,
Sender 4), plus figures that sit behind a slider or in the other billing view
(MailerLite annual equivalents, EmailOctopus monthly, Mailjet monthly,
GetResponse free-plan caps, HubSpot Professional monthly). None of them is
described anywhere as unchanged.

## Reconciliation against the site source

Checks run on the generated files, not on the script's intentions:

1. **Database record vs. dataset.** Every core price was compared with the
   corresponding numeric field in the site's pricing database record.
   Result: **one difference, and it is the documented one** — HubSpot
   Professional monthly billing is $890 in the dataset, because the site
   record stores the $800 annual-billing figure in both numeric fields and
   states "$890/month on monthly billing" in its price note. The build
   asserts that wording before applying the figure, so the exception cannot
   outlive its source.
2. **Other documented reconciliations** (asserted at build time, listed in
   the script header): HubSpot Enterprise emits no monthly row (annual
   billing only); Brevo annual prices are the yearly totals stated in the
   site price notes — $97, $194 and $5,389 per year — kept as `per_year`
   rather than divided into invented monthly equivalents.
3. **Site pages vs. dataset.** Every non-zero core price (59 rows) was
   searched for, as a formatted price string, on that tool's
   `pricing-database/<slug>/` page in the site source. **59 of 59 present,
   0 missing** — including the $890 HubSpot figure and the Brevo yearly
   totals. Systeme.io and GoHighLevel rows are parsed directly out of the
   comparison page's plan tables, and the build asserts that the page still
   states the 2026-12-16 verification date, the usage rates it quotes, and
   the annual-billing terms.
4. **History and coverage** are parsed from the price-change history page
   (4 timeline events, 14 coverage rows); the build fails if the coverage
   table is not 14 tools.
5. **Keys and links.** 0 duplicate tool × plan × billing keys. Every
   `source_url` is an `https://` vendor page; **0 affiliate or redirect
   links** appear as sources.

## File validity

- `pricing.csv`: 87 lines including the header, 23 columns, 0 ragged rows.
- `price-change-history.csv`: 5 lines, 7 columns, 0 ragged rows.
- `monitoring-coverage.csv`: 15 lines, 4 columns, 0 ragged rows.
- `pricing.json`: parses; 86 records, 4 history events, 14 coverage rows,
  plus metadata (publisher, license, attribution, sources, dates).
- **CSV vs. JSON: 0 field mismatches** across all 86 rows × 23 fields, with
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
| `price_usd` / `price_unit` | 9 | 7 custom/quote plans (GetResponse MAX, MailerLite Enterprise, Campaign Monitor Enterprise, EmailOctopus Custom, beehiiv Enterprise, Sender Enterprise, Mailjet Custom) and 2 unverified Mailchimp starting prices. |
| `contacts_or_subscribers_tier` | 31 | Our record states no explicit tier for the recorded price (unlimited contacts, volume-priced plans, Constant Contact starting counts, custom plans). The text field still carries the terms. |
| `send_limits` | 5 | ActiveCampaign: the official-page record does not state send limits. |
| `users` | 32 | Not recorded on the official pages we read, or priced per seat. |
| `price_note` | 11 | Free plans with no price detail beyond their caps. |

No empty field was filled from a third-party site, a search result, a
discount percentage applied backwards, or a neighbouring tier.

## Known open items carried into this snapshot

- Rendered-page confirmation is still outstanding for the six
  JavaScript-rendered paid price sets, HubSpot Starter's list price and
  promotion terms, AWeber Unlimited's presence, and GetResponse's free-plan
  caps.
- Pending incorporations, noted in `antenna_notes` only: GetResponse
  Enterprise/MAX naming and 5 Creator users, Constant Contact's $0.002
  per-send overage, Campaign Monitor's 500-email trial limit, Mailchimp
  Premium's maximum-contact wording.
- The change log is short because monitoring began 2026-11-29. Four events
  is the honest count, not a market statistic.

See `README.md` for the limitations in full and `UPDATE.md` for how a
confirmed change gets in.
