# Update procedure — from antenna finding to published dataset

One page. The rule underneath all of it: **the site record is the source of
truth, and this dataset is generated from it.** Never edit `pricing.csv` or
`pricing.json` by hand; a hand edit is a number with no provenance, and the
next build would silently erase or contradict it.

## 1. Antenna run (Tuesday and Friday)

1. Fetch each tracked tool's official pricing page (the `source_url` values
   in `pricing.csv`) and save a dated snapshot per tool, including what
   could **not** be read. Text extraction misses JavaScript-rendered prices,
   sliders and the billing view the page is not in — that is expected, and it
   is recorded, not worked around by guessing.
2. Diff the snapshot against the site record. Sort every difference into
   exactly one bucket:
   - **Confirmed change** — the official page states a different price, cap,
     plan name or term, and you can point at the words.
   - **Candidate** — a difference that text extraction cannot settle (display
     price without terms, a plan missing from one official page but present
     on another, a rename in one place only).
   - **Not read** — the figure was not in the extraction at all.
   - **Reconfirmed / partially reconfirmed** — read again, and it matched.
3. A detected change larger than 20% is flagged and re-verified before
   anything is published.

"Not read" is never written up as "unchanged", in the log, the dataset or a
report.

## 2. Confirm before incorporating

Candidates and not-read paid prices go to a rendered-page (browser) check,
batched into one session. Until that check happens:

- the site record keeps the earlier verified figure and its date;
- the candidate lives in the antenna queue and, in the dataset, only in
  `antenna_notes` — never in `price_usd`, `plan` or a caps field;
- no entry is written into the price-change log. The log records changes we
  have actually detected on official pages, not suspicions.

The 2026-12-18 backlog (six JavaScript-rendered price sets, HubSpot
Starter's $7 display, AWeber Unlimited, GetResponse naming and free plan)
was settled by the 2026-12-20 rendered-page / official-file follow-up, with
no confirmed vendor price change: a promotion, a current-display update,
regional prices, three not-shown displays and one correction of our own
record. Standing rules from that round: a plan not shown is never written as
discontinued; a difference against a record whose date, region and terms
were not fixed is a current-display update, not a change-log entry; regional
displays stay separate from reference figures; and a row a follow-up did not
touch keeps its earlier status and check date. Still pending: Constant
Contact's $0.002 per-send overage (notes only), and the seven rows not
re-read on 2026-12-18 (HubSpot Professional monthly, MailerLite annual
equivalents, EmailOctopus Pro monthly, Mailjet monthly).

## 3. Update the site record first

For a confirmed change, in one pass:

1. `files/free-site/data/tools.json` — the plan figures, the tool's
   `verifiedOn`, and the `source`/`provenance` wording.
2. The tool's `pricing-database/<slug>/` page, and any comparison, index or
   calculator page that states the old figure.
3. `price-change-history/` — a timeline entry with the date observed, the
   effective date **only if the vendor states one**, what changed in our own
   words with the figures, and `Source: <official page>, checked <date>.`
   Update the monitoring-coverage table and the RSS feed in the same pass.
4. Deploy, and confirm the new figure on the live URL. An edited file is not
   a published correction.

Systeme.io and GoHighLevel have no `tools.json` record: their source of truth
is the plan tables in `email-tool-vs-all-in-one/`, with the verification date
stated on that page. If that date changes, update the assertions and dates in
`build_dataset.py` in the same commit — the build is meant to fail loudly
rather than publish a stale date.

## 4. Regenerate the dataset

1. In `build_dataset.py`, set the run dates (`ANTENNA_DATE`,
   `RENDERED_DATE`, `SNAPSHOT_DATE`) to the new run, and rewrite the
   `STATUS` entries the run actually changed. `last_antenna_check` is per
   row; untouched rows keep the earlier date. Do not carry a
   "reconfirmed" status forward from an older run, and do not downgrade a row
   the run did not touch without saying why in `antenna_notes`.
2. New tool or plan? Add its `TIERS` entry only if the site record states the
   tier explicitly, and its `STATUS` entry — the build raises on a row with
   no status, on purpose.
3. Run it:

   ```sh
   python3 build_dataset.py            # defaults: ../../files/free-site -> .
   python3 build_dataset.py --site PATH --out PATH
   ```

   It rewrites `pricing.csv`, `pricing.json`, `price-change-history.csv` and
   `monitoring-coverage.csv`, and prints counts, status breakdown, empty
   prices and every reconciliation it applied.

## 5. QA before publishing

Re-run the checks in `QA.md` and update its numbers; do not publish on the
previous snapshot's QA.

- Row, plan and tool counts; status and verified-date breakdown.
- Every core price equals `tools.json`, except the documented
  reconciliations (HubSpot Professional monthly, HubSpot Enterprise annual
  only, the `EXTRA_TIERS` bands asserted against price notes, not-shown and
  custom rows with no price) — any new exception gets documented in the
  script, `QA.md` and the README, or it does not ship.
- Every non-zero core price string appears on the tool's site page.
- No duplicate tool × plan × billing × band keys; every `source_url` is an official
  `https://` page and none is an affiliate or redirect link.
- CSV parses, JSON parses, and the two agree row for row.
- Brand check: only SaaS Stack Review, `saasstackreview`,
  hello@saasstackreview.com and https://saasstackreview.com/ identify the
  publisher anywhere in the folder. Search the folder against the private
  term list kept outside the dataset (the list itself never enters the
  dataset, the script or a report) and require zero matches.
- Empty fields are still empty for a stated reason. A gap that got filled
  needs an official page and a date behind it.

## 6. Publish and announce

1. Update the README snapshot line (counts, antenna date, limitations) and
   the NOTICE.md attribution example dates if the window moved.
   In the same pass, update the row count and snapshot date everywhere the
   site carries them — the home page stat, the pricing-database stat,
   how-we-verify-pricing's open-dataset section, and About — so the site and
   the dataset never state different snapshots. Terms deliberately carries
   no count, so it cannot go stale with a snapshot.
2. Publish the folder as one unit, so the README, license and QA always
   describe the data beside them. Keep the version/date visible in the
   release note: what changed, which rows moved status, and what is still
   unread or unresolved.
3. If a figure was wrong rather than merely old, say so plainly in the
   release note and in the site log. Corrections are part of the product.

## Cadence and ownership

- Antenna: Tuesday and Friday. Dataset rebuild: whenever a confirmed change
  lands on the site, and at minimum after each antenna run that moves a
  verification status — a status-only update is still information.
- Rendered-page confirmation is batched whenever a text run cannot read a
  price set; the 2026-12-20 round cleared the first such backlog. Until a
  backlog clears, the limitations section of the README stays as written.
- Questions and corrections: hello@saasstackreview.com ·
  https://saasstackreview.com/
