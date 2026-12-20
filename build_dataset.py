#!/usr/bin/env python3
"""Build the SaaS Stack Review pricing dataset from the site source.

Sources of truth (no hand-typed new prices):
  * <site>/data/tools.json            -- the 14-tool pricing database behind
                                         https://saasstackreview.com/pricing-database/
  * <site>/email-tool-vs-all-in-one/  -- Systeme.io / GoHighLevel plan tables
                                         (official prices verified 2026-12-16)
  * <site>/price-change-history/      -- recorded events + monitoring coverage

Verification status per row comes from the 2026-12-18 price-antenna run
(text extraction of each vendor's official pricing page) plus the
2026-12-20 rendered-page / official-file follow-up that re-read the six
JavaScript-rendered price sets (Kit, Mailchimp, ActiveCampaign, Brevo,
Campaign Monitor, Sender), re-confirmed HubSpot Starter's list price, and
checked AWeber's and GetResponse's plan display. Rendered checks were logged
out, viewed from Japan, with USD selected where a currency switch was
offered; regional displays are labelled as such and never passed off as US
prices. A plan not shown on a pricing page is recorded as not shown, never
as discontinued. The 2026-12-20 checks produced no confirmed vendor price
change: Campaign Monitor's figures are a current-display update (the earlier
record's basis was not fixed tightly enough to call the difference a
change), Kit's 3.5% + $0.30 selling fee corrects our own earlier log entry,
and Mailchimp's paid figures are official-guide references with the region
not stated. Rows the follow-up did not touch keep their 2026-12-18 status
and check date.

Documented reconciliations (the only places a dataset price is not a direct
copy of a tools.json numeric field -- each is asserted against the site's own
price note at build time):
  1. HubSpot Professional monthly billing is $890 (tools.json stores the
     $800 annual-billing figure in both numeric fields; its price note states
     "$890/month on monthly billing").
  2. HubSpot Enterprise is annual billing only, so no monthly row is emitted.
  3. Additional verified tier rows (EXTRA_TIERS below): the subscriber bands
     re-read on 2026-12-20 for Kit (3,000 / 5,000 / 10,000), Sender
     (1,000 / 2,500 / 5,000 / 10,000) and Campaign Monitor (501-2,500) live
     in the site record's price notes, not its numeric starting-price
     fields. Each band is asserted against the price note at build time.
     Annual figures are emitted only where the note states one -- Sender's
     5,000 / 10,000 annual prices are NOT computed from its 20% discount.
     Older bands that were not re-read in this round (e.g. EmailOctopus)
     stay in price_note only, so this is not a full tier matrix.
  4. Brevo annual prices were yearly totals in the 2026-12-18 snapshot; the
     2026-12-20 rendered check read monthly figures billed yearly
     ($8.08 / $16.17 / $449.08) directly into the site record, so that
     reconciliation is retired. Brevo Enterprise showed "Custom price"
     with no starting figure, so it is a custom row with no price.
  5. Not-shown plans keep a row with no price: AWeber Unlimited (no card or
     mention on the pricing page, 2026-12-20; the old $899 is not a current
     price) and GetResponse Free (14-day trial shown instead). Neither is
     asserted to be discontinued. ActiveCampaign showed annual billing
     only, so it has no monthly rows.

Empty fields stay empty. Custom/quote plans and unverified prices get a row
with no price, so the gap is visible instead of estimated.

Usage:  python3 build_dataset.py [--site PATH] [--out PATH]
Defaults: site = ../../files/free-site relative to this file; out = this dir.
"""

import argparse
import csv
import html as html_mod
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ANTENNA_DATE = "2026-12-18"      # full text-antenna run (16/16 pages)
RENDERED_DATE = "2026-12-20"     # rendered-page / official-file follow-up
SNAPSHOT_DATE = "2026-12-20"
SITE_URL = "https://saasstackreview.com/"

RECONFIRMED = "verified_antenna_reconfirmed_2026-12-18"
PARTIAL = "verified_antenna_partially_reconfirmed_2026-12-18"
NOT_READ = "verified_prior_antenna_not_read_2026-12-18"
UNRESOLVED = "verified_prior_antenna_unresolved_2026-12-18"
PRESENCE = "verified_prior_presence_unconfirmed_2026-12-18"
CUSTOM = "custom_quote_no_public_price"
UNVERIFIED = "price_unverified_left_empty"
RECONFIRMED20 = "verified_rendered_page_or_official_file_2026-12-20"
PARTIAL20 = "verified_partially_reconfirmed_2026-12-20"
GUIDE20 = "verified_official_guide_region_not_stated_2026-12-20"
NOT_SHOWN20 = "not_shown_on_pricing_page_2026-12-20"

FIELDS = [
    "tool", "tool_slug", "dataset_scope", "plan", "billing", "price_usd",
    "price_unit", "currency", "pricing_model",
    "contacts_or_subscribers_tier", "contacts_or_subscribers", "send_limits",
    "users", "free_plan_available", "free_plan_caps", "source_url",
    "verified_date", "last_antenna_check", "verification_status",
    "antenna_notes", "tool_billing_notes", "price_note", "notes",
]

# Contact/subscriber count the recorded price or cap refers to, only where the
# site record states one explicitly. Absent = left empty on purpose (e.g.
# Constant Contact starting contact counts are not stated in our record).
TIERS = {
    ("hubspot", "Starter"): 1000, ("hubspot", "Professional"): 2000,
    ("hubspot", "Enterprise"): 10000,
    ("kit", "Free"): 10000, ("kit", "Creator"): 1000, ("kit", "Pro"): 1000,
    ("getresponse", "Starter"): 1000,
    ("getresponse", "Marketer"): 1000, ("getresponse", "Creator"): 1000,
    ("mailchimp", "Free"): 250, ("mailchimp", "Essentials"): 500,
    ("mailchimp", "Standard"): 500, ("mailchimp", "Premium"): 10000,
    ("activecampaign", "Starter"): 1000, ("activecampaign", "Plus"): 1000,
    ("activecampaign", "Pro"): 1000, ("activecampaign", "Enterprise"): 1000,
    ("brevo", "Free"): 100000, ("brevo", "Starter"): 500,
    ("mailerlite", "Free"): 250, ("mailerlite", "Comfort"): 500,
    ("mailerlite", "Power"): 500,
    ("aweber", "Free"): 500, ("aweber", "Lite"): 500, ("aweber", "Plus"): 500,
    ("campaign-monitor", "Lite"): 500, ("campaign-monitor", "Essentials"): 500,
    ("campaign-monitor", "Premier"): 500,
    ("emailoctopus", "Starter"): 2500, ("emailoctopus", "Pro"): 500,
    ("beehiiv", "Free"): 2500, ("beehiiv", "Lite"): 1000,
    ("beehiiv", "Pro"): 1000,
    ("sender", "Free Forever"): 2500, ("sender", "Standard"): 500,
    ("sender", "Professional"): 500,
    ("mailjet", "Free"): 1000, ("mailjet", "Starter"): 2000,
    ("systeme-io", "Free"): 2000, ("systeme-io", "Startup"): 5000,
    ("systeme-io", "Webinar"): 10000,
}

# Additional subscriber bands re-read 2026-12-20, asserted against the site
# price note (see reconciliation 3 in the header).
# (slug, plan) -> (note fragments that must be present,
#                  [(tier, billing, price, contacts text), ...])
EXTRA_TIERS = {
    ("kit", "Creator"): (
        ["At 3,000 subscribers: $59/month, $50/month billed yearly",
         "At 5,000: $89/month, $75/month billed yearly",
         "At 10,000: $139/month, $116/month billed yearly"],
        [(3000, "monthly", 59), (3000, "annual", 50),
         (5000, "monthly", 89), (5000, "annual", 75),
         (10000, "monthly", 139), (10000, "annual", 116)]),
    ("kit", "Pro"): (
        ["At 3,000 subscribers: $99/month, $83/month billed yearly",
         "At 5,000: $139/month, $116/month billed yearly",
         "At 10,000: $189/month, $158/month billed yearly"],
        [(3000, "monthly", 99), (3000, "annual", 83),
         (5000, "monthly", 139), (5000, "annual", 116),
         (10000, "monthly", 189), (10000, "annual", 158)]),
    ("sender", "Standard"): (
        ["$15/month at 1,000 subscribers", "$27/month at 2,500 subscribers",
         "$12/month at 1,000", "$21.60/month at 2,500",
         "At 5,000 subscribers: $39/month", "at 10,000: $69/month"],
        [(1000, "monthly", 15), (1000, "annual", 12),
         (2500, "monthly", 27), (2500, "annual", 21.6),
         (5000, "monthly", 39), (10000, "monthly", 69)]),
    ("sender", "Professional"): (
        ["$20/month at 1,000 subscribers", "$44/month at 2,500 subscribers",
         "$16/month at 1,000",
         "At 5,000 subscribers: $79/month", "at 10,000: $127/month"],
        [(1000, "monthly", 20), (1000, "annual", 16),
         (2500, "monthly", 44),
         (5000, "monthly", 79), (10000, "monthly", 127)]),
    ("campaign-monitor", "Lite"): (
        ["At 501-2,500 subscribers: $47/month on monthly billing"],
        [(2500, "monthly", 47)]),
    ("campaign-monitor", "Essentials"): (
        ["At 501-2,500 subscribers: $74/month on monthly billing"],
        [(2500, "monthly", 74)]),
    ("campaign-monitor", "Premier"): (
        ["At 501-2,500 subscribers: $182/month on monthly billing"],
        [(2500, "monthly", 182)]),
}

JS = ("Paid prices are JavaScript-rendered and were not readable in the "
      "2026-12-18 text extraction; the earlier verified figure is kept and "
      "is not claimed to be unchanged.")

# (slug, plan, billing-or-"*") -> (status, antenna note). Most specific wins.
STATUS = {
    ("hubspot", "Free", "*"): (PARTIAL, "2026-12-18: 2,000 sends/month and branding re-read; the 2-user cap was not in the extraction."),
    ("hubspot", "Starter", "*"): (RECONFIRMED20, "2026-12-18: the pricing-page extraction showed only a $7/month display price. 2026-12-20: HubSpot's official Starter page re-confirmed the list price (normally $20/month per seat) and the limited-time offer for new customers ($7 annual / $10 monthly), so the $7 was a promotion, not a list-price change. Budget at $20/seat."),
    ("hubspot", "Professional", "monthly"): (NOT_READ, "2026-12-18: only the $800 annual-billing figure was in the extraction; the $890 monthly-billing figure, onboarding fee and extra-contact block price were not re-read."),
    ("hubspot", "Professional", "annual"): (PARTIAL, "2026-12-18: $800/month, 2,000 included marketing contacts, 10x sends and 3 Core Seats re-read; onboarding fee and extra-contact block price were not in the extraction."),
    ("hubspot", "Enterprise", "*"): (PARTIAL, "2026-12-18: $3,600/month, 10,000 included marketing contacts, 20x sends and 5 Core Seats re-read; onboarding fee was not in the extraction."),
    ("kit", "Free", "*"): (PARTIAL, "2026-12-18: 10,000-subscriber cap and user counts re-read; send terms were not fully in the extraction. The 2026-12-20 rendered check covered the paid tiers and selling fees, not the free caps."),
    ("kit", "Creator", "*"): (RECONFIRMED20, "2026-12-20 rendered-page check (logged out, from Japan, USD): paid tiers at 1,000 / 3,000 / 5,000 / 10,000 subscribers re-read on kit.com/pricing, monthly and billed yearly -- the 5,000 Creator figure is $89/month ($75 billed yearly), back in the record with a source after being removed on 2026-12-19 for having none. Selling fee 3.5% + $0.30 per transaction on all plans, Paid Recommendations 23.5%; our earlier log entry recording a fee change was our own record's error, corrected 2026-12-20, not a Kit price change. No confirmed Kit price change."),
    ("kit", "Pro", "*"): (RECONFIRMED20, "2026-12-20 rendered-page check (logged out, from Japan, USD): paid tiers at 1,000 / 3,000 / 5,000 / 10,000 subscribers re-read on kit.com/pricing, monthly and billed yearly -- the 5,000 Creator figure is $89/month ($75 billed yearly), back in the record with a source after being removed on 2026-12-19 for having none. Selling fee 3.5% + $0.30 per transaction on all plans, Paid Recommendations 23.5%; our earlier log entry recording a fee change was our own record's error, corrected 2026-12-20, not a Kit price change. No confirmed Kit price change."),
    ("getresponse", "Free", "*"): (NOT_SHOWN20, "2026-12-20: no free-plan card or column on the official pricing page -- a 14-day trial only. The earlier record (500 contacts, 2,500 newsletter sends/month, 2026-11-29) is kept in the price note as history. Not shown is not a vendor statement that the plan was discontinued, so no price and no caps are asserted as current."),
    ("getresponse", "Starter", "*"): (RECONFIRMED, "2026-12-18: price, annual discount and unlimited sends re-read and matched."),
    ("getresponse", "Marketer", "*"): (RECONFIRMED, "2026-12-18: price, annual discount and unlimited sends re-read and matched."),
    ("getresponse", "Creator", "*"): (PARTIAL20, "2026-12-18: price re-read and matched. 2026-12-20: 5 Creator users confirmed on the official pages and incorporated; the paid price itself was not re-read that day."),
    ("getresponse", "Enterprise (GetResponse MAX)", "*"): (CUSTOM, "2026-12-20: the pricing page labels the custom tier 'Enterprise' and official help states the Enterprise package belongs to the GetResponse MAX brand, so the record now carries both names. No public price.", "2026-12-20"),
    ("mailchimp", "Free", "*"): (RECONFIRMED, "2026-12-18: 250 contacts, 500 sends/month, 250/day, 1 seat and 1 audience re-read and matched."),
    ("mailchimp", "Essentials", "*"): (GUIDE20, "2026-12-20: paid figures are from Mailchimp's official guide and pricing-page index, with the region not stated -- a consistent reference, not a confirmed current US price. Viewed from Japan the pricing page first showed JPY and, after switching to USD, regional figures (Essentials $7.99 and Standard $11.68 at 500 contacts, Premium $233.54 at 10,000); those are kept separate in the price note and never mixed into comparisons. No confirmed Mailchimp price change."),
    ("mailchimp", "Standard", "*"): (GUIDE20, "2026-12-20: paid figures are from Mailchimp's official guide and pricing-page index, with the region not stated -- a consistent reference, not a confirmed current US price. Viewed from Japan the pricing page first showed JPY and, after switching to USD, regional figures (Essentials $7.99 and Standard $11.68 at 500 contacts, Premium $233.54 at 10,000); those are kept separate in the price note and never mixed into comparisons. No confirmed Mailchimp price change."),
    ("mailchimp", "Premium", "*"): (GUIDE20, "2026-12-20: $350/month from Mailchimp's official guide and pricing-page index, region not stated -- not a confirmed current US price. From Japan with USD selected the regular price shown at 10,000 contacts was $233.54, a regional display kept separate. The comparison pages point to a custom plan above the published bands (high-volume above 200,000 contacts, custom Premium above 250,000), so 200,000 is no longer written as a storage ceiling."),
    ("activecampaign", "*", "*"): (RECONFIRMED20, "2026-12-20 rendered-page check (logged out, from Japan, USD, 1,000 contacts): annual billing only -- Starter $15 / Plus $49 / Pro $79 / Enterprise $145 per month billed annually, sends 10x / 10x / 12x / 15x the contact tier, 14-day trial with no credit card. No monthly-billing prices were displayed, so none are recorded. No confirmed price change."),
    ("brevo", "Free", "*"): (PARTIAL, "2026-12-18: 300 emails/day re-read; the 100,000-contact storage cap was not in the extraction. The 2026-12-20 rendered check covered the paid plans."),
    ("brevo", "Enterprise", "*"): (CUSTOM, "2026-12-20: 'Custom price' on the official pricing page, with no starting figure shown. Our earlier $2,499 is not carried as a current price, and a missing figure is not asserted as a price change.", "2026-12-20"),
    ("brevo", "*", "*"): (RECONFIRMED20, "2026-12-20 rendered-page check (logged out, from Japan; the page first showed JPY, then USD was selected): Starter $9 / Standard $18 / Professional $499 monthly, $8.08 / $16.17 / $449.08 per month billed yearly. The yearly figures replace the yearly totals in the 2026-12-18 snapshot because the page now states monthly equivalents directly. No confirmed price change."),
    ("mailerlite", "Free", "*"): (RECONFIRMED, "2026-12-18: 250 subscribers, 2,500 emails/month and 2 seats re-read and matched."),
    ("mailerlite", "Comfort", "monthly"): (PARTIAL, "2026-12-18: $12 starting price, 10x sends and 3 seats re-read; the 500-subscriber starting tier was not explicit in the extraction."),
    ("mailerlite", "Power", "monthly"): (PARTIAL, "2026-12-18: $25 starting price and unlimited sending up to 200,000 subscribers re-read; the 500-subscriber starting tier was not explicit in the extraction."),
    ("mailerlite", "Comfort", "annual"): (NOT_READ, "2026-12-18: the 10% annual discount was re-read, but the annual-billing monthly equivalent was not directly in the extraction."),
    ("mailerlite", "Power", "annual"): (NOT_READ, "2026-12-18: the 10% annual discount was re-read, but the annual-billing monthly equivalent was not directly in the extraction."),
    ("aweber", "Free", "*"): (RECONFIRMED, "2026-12-18: 500 subscribers and 3,000 sends/month re-read and matched."),
    ("aweber", "Lite", "*"): (PARTIAL20, "2026-12-18: prices and tier table re-read and matched. 2026-12-20: plan display re-checked (Lite sends 10x the subscriber tier); starting prices were not re-read that day."),
    ("aweber", "Plus", "*"): (PARTIAL20, "2026-12-18: prices and tier table re-read and matched. 2026-12-20: plan display re-checked (Plus sends 12x; $875 at the largest band shown); starting prices were not re-read that day."),
    ("aweber", "Unlimited", "*"): (NOT_SHOWN20, "2026-12-20: no Unlimited card or mention on the official pricing page, even at the largest band shown (Plus $875). Other official pages have mentioned $899/month for large lists, so not shown is not recorded as discontinued -- and $899 is no longer carried as a current price."),
    ("constant-contact", "*", "*"): (RECONFIRMED, "2026-12-18: starting prices, annual figures and send multiples re-read and matched. The same extraction states an overage rate of $0.002 per send, which our site record does not yet carry; it is noted here only."),
    ("campaign-monitor", "Lite", "*"): (RECONFIRMED20, "2026-12-20 rendered-page check (logged out, from Japan, USD): 0-500 subscribers Lite $13 / Essentials $31 / Premier $171 on monthly billing, 501-2,500 at $47 / $74 / $182, 30-day trial covering 500 contacts and 500 emails. These replace our earlier starting figures ($12 / $29 / $159, from the vendor's plan-comparison page) as the current display; the earlier record's date, region and terms were not fixed tightly enough to call the difference a confirmed price change, so no change-log entry and no price-rise claim."),
    ("campaign-monitor", "Essentials", "annual"): (RECONFIRMED20, "2026-12-20: $22.45/month billed annually was shown with an extra 20% off promotion, so treat this annual figure as promotional, not a list price. " + "2026-12-20 rendered-page check (logged out, from Japan, USD): 0-500 subscribers Lite $13 / Essentials $31 / Premier $171 on monthly billing, 501-2,500 at $47 / $74 / $182, 30-day trial covering 500 contacts and 500 emails. These replace our earlier starting figures ($12 / $29 / $159, from the vendor's plan-comparison page) as the current display; the earlier record's date, region and terms were not fixed tightly enough to call the difference a confirmed price change, so no change-log entry and no price-rise claim."),
    ("campaign-monitor", "Essentials", "*"): (RECONFIRMED20, "2026-12-20 rendered-page check (logged out, from Japan, USD): 0-500 subscribers Lite $13 / Essentials $31 / Premier $171 on monthly billing, 501-2,500 at $47 / $74 / $182, 30-day trial covering 500 contacts and 500 emails. These replace our earlier starting figures ($12 / $29 / $159, from the vendor's plan-comparison page) as the current display; the earlier record's date, region and terms were not fixed tightly enough to call the difference a confirmed price change, so no change-log entry and no price-rise claim."),
    ("campaign-monitor", "Premier", "*"): (RECONFIRMED20, "2026-12-20 rendered-page check (logged out, from Japan, USD): 0-500 subscribers Lite $13 / Essentials $31 / Premier $171 on monthly billing, 501-2,500 at $47 / $74 / $182, 30-day trial covering 500 contacts and 500 emails. These replace our earlier starting figures ($12 / $29 / $159, from the vendor's plan-comparison page) as the current display; the earlier record's date, region and terms were not fixed tightly enough to call the difference a confirmed price change, so no change-log entry and no price-rise claim."),
    ("campaign-monitor", "Enterprise", "*"): (CUSTOM, "No public price; custom annual contract.", "2026-12-20"),
    ("emailoctopus", "Starter", "*"): (RECONFIRMED, "2026-12-18: 2,500 subscribers, 10,000 emails/month and free-plan caps re-read and matched."),
    ("emailoctopus", "Pro", "monthly"): (NOT_READ, "2026-12-18: the monthly-billing figure and the tier table sit behind a slider and were not in the extraction."),
    ("emailoctopus", "Pro", "annual"): (PARTIAL, "2026-12-18: $9/month billed yearly re-read; the higher tier prices in the price note were not in the extraction."),
    ("beehiiv", "Free", "*"): (RECONFIRMED, "2026-12-18: 2,500 subscribers, 1 seat and unlimited sends re-read and matched."),
    ("beehiiv", "Lite", "*"): (RECONFIRMED, "2026-12-18: $49/month on yearly billing at the 1,000-subscriber setting re-read and matched. No monthly-billing price is recorded, because none was verified."),
    ("beehiiv", "Pro", "*"): (RECONFIRMED, "2026-12-18: $95/month on yearly billing at the 1,000-subscriber setting re-read and matched. No monthly-billing price is recorded, because none was verified."),
    ("sender", "Free Forever", "*"): (PARTIAL20, "2026-12-18: 15,000 emails/month and 1 seat re-read. 2026-12-20: Sender's official pricing file (last updated 2026-12-10) re-read for the paid tiers; the file states the live slider prevails if they differ."),
    ("sender", "Standard", "*"): (RECONFIRMED20, "2026-12-20: Sender's official pricing file (sender.net/pricing.md, last updated 2026-12-10) re-read -- starting prices, the 1,000 / 2,500 / 5,000 / 10,000 subscriber bands and annual billing at 20% off permanently, including at renewal. The file states the live slider prevails if they differ. Annual rows exist only where the file states a figure; 5,000 / 10,000 annual prices are not computed from the discount. Prices exclude VAT. No confirmed price change."),
    ("sender", "Professional", "*"): (RECONFIRMED20, "2026-12-20: Sender's official pricing file (sender.net/pricing.md, last updated 2026-12-10) re-read -- starting prices, the 1,000 / 2,500 / 5,000 / 10,000 subscriber bands and annual billing at 20% off permanently, including at renewal. The file states the live slider prevails if they differ. Annual rows exist only where the file states a figure; 5,000 / 10,000 annual prices are not computed from the discount. Prices exclude VAT. No confirmed price change."),
    ("mailjet", "Free", "*"): (RECONFIRMED, "2026-12-18: 6,000 emails/month, 200/day and 1,000 contacts re-read and matched."),
    ("mailjet", "*", "annual"): (RECONFIRMED, "2026-12-18: annual-billing figure re-read and matched (page was in annual view)."),
    ("mailjet", "*", "monthly"): (NOT_READ, "2026-12-18: the page extraction was in annual-billing view only, so the monthly-billing figure was not directly re-read."),
    ("systeme-io", "*", "*"): (PARTIAL, "Verified 2026-12-16 on the official pricing page. 2026-12-18: plan prices and contact caps re-read in the page FAQ and matched; comparison-table detail limits and annual totals were not in the extraction."),
    ("gohighlevel", "*", "*"): (PARTIAL, "Verified 2026-12-16 on the official pricing page and help center. 2026-12-18: plan prices, sub-accounts and unlimited contacts/users re-read in the page FAQ and matched; annual prices and usage rates were not in the extraction."),
}


def status_for(slug, plan, billing):
    """(status, note, last check date). The date is the one embedded in a
    dated status, an explicit third element, or the 2026-12-18 antenna run
    -- a row the 2026-12-20 follow-up did not touch never claims that date."""
    for key in ((slug, plan, billing), (slug, plan, "*"),
                (slug, "*", billing), (slug, "*", "*")):
        if key in STATUS:
            entry = STATUS[key]
            if len(entry) == 3:
                return entry
            m = re.search(r"(\d{4}-\d{2}-\d{2})$", entry[0])
            return entry[0], entry[1], (m.group(1) if m else ANTENNA_DATE)
    if billing == "custom":
        return CUSTOM, "No public price; quote or sales contact only.", ANTENNA_DATE
    raise KeyError(f"no antenna status defined for {slug}/{plan}/{billing}")


class TableParser(HTMLParser):
    """Collect tables as lists of rows of plain-text cells."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables, self._t, self._r, self._c = [], None, None, None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self._t = []
        elif tag == "tr" and self._t is not None:
            self._r = []
        elif tag in ("td", "th") and self._r is not None:
            self._c = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._c is not None:
            self._r.append(re.sub(r"\s+", " ", "".join(self._c)).strip())
            self._c = None
        elif tag == "tr" and self._r is not None:
            if self._r:
                self._t.append(self._r)
            self._r = None
        elif tag == "table" and self._t is not None:
            self.tables.append(self._t)
            self._t = None

    def handle_data(self, data):
        if self._c is not None:
            self._c.append(data)


def plain(fragment):
    text = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html_mod.unescape(text)).strip()


def money(text):
    m = re.search(r"\$([\d,]+(?:\.\d+)?)", text)
    if not m:
        raise ValueError(f"no price in {text!r}")
    return float(m.group(1).replace(",", ""))


def row(**kw):
    r = {f: "" for f in FIELDS}
    r.update(kw)
    r["currency"] = "USD"
    r.setdefault("last_antenna_check", ANTENNA_DATE)
    if not r["last_antenna_check"]:
        r["last_antenna_check"] = ANTENNA_DATE
    return r


def core_rows(site):
    data = json.loads((site / "data" / "tools.json").read_text(encoding="utf-8"))
    rows, checks = [], []
    assert len(data["tools"]) == 14, len(data["tools"])
    for t in data["tools"]:
        for p in t["plans"]:
            slug, plan = t["slug"], p["name"]
            note = p.get("priceNote") or ""
            base = dict(
                tool=t["name"], tool_slug=slug, dataset_scope="core_14",
                plan=plan, pricing_model=t.get("pricingModel") or "",
                contacts_or_subscribers_tier=TIERS.get((slug, plan), ""),
                contacts_or_subscribers=p.get("contacts") or "",
                send_limits=p.get("sends") or "", users=p.get("users") or "",
                free_plan_available=str(bool(t["freePlan"]["available"])).lower(),
                free_plan_caps=t["freePlan"]["summary"],
                source_url=t["pricingPage"], verified_date=t["verifiedOn"],
                tool_billing_notes=t.get("annualBillingNote") or "",
                price_note=note, notes=p.get("notes") or "",
            )
            monthly, annual = p.get("priceMonthly"), p.get("priceAnnualPerMonth")
            priced = []  # (billing, price, unit)

            if monthly == 0:
                priced.append(("free", 0, "per_month"))
            elif monthly is None and annual is None:
                if re.search(r"custom|quote", note, re.I):
                    priced.append(("custom", "", ""))
                else:
                    priced.append(("not_stated", "", ""))
            else:
                if monthly is not None:
                    if (slug, plan) == ("hubspot", "Professional"):
                        assert "$890/month on monthly billing" in note, note
                        monthly = 890
                        checks.append("HubSpot Professional monthly = 890 from site price note (tools.json numeric field holds the 800 annual figure)")
                    if (slug, plan) == ("hubspot", "Enterprise"):
                        assert "annual billing only" in note, note
                        checks.append("HubSpot Enterprise: no monthly row (annual billing only, per site price note)")
                    else:
                        unit = ("per_seat_per_month"
                                if (slug, plan) == ("hubspot", "Starter")
                                else "per_month")
                        priced.append(("monthly", monthly, unit))
                if annual is not None:
                    priced.append(("annual", annual, "per_month"))
                elif slug == "brevo":
                    m = re.search(r"\$([\d,]+)/year", note)
                    if m:
                        priced.append(("annual", float(m.group(1).replace(",", "")), "per_year"))
                        checks.append(f"Brevo {plan} annual = {m.group(1)} per year from site price note (not divided)")

            for billing, price, unit in priced:
                status, antenna, checked = status_for(slug, plan, billing)
                if billing == "custom" and status not in (CUSTOM,):
                    status = CUSTOM
                rows.append(row(**base, billing=billing, price_usd=price,
                                price_unit=unit, verification_status=status,
                                antenna_notes=antenna,
                                last_antenna_check=checked))

            if (slug, plan) in EXTRA_TIERS:
                fragments, bands = EXTRA_TIERS[(slug, plan)]
                for frag in fragments:
                    assert frag in note, f"{slug}/{plan} price note no longer states: {frag}"
                for tier, billing, price in bands:
                    status, antenna, checked = status_for(slug, plan, billing)
                    band = dict(base)
                    band["contacts_or_subscribers_tier"] = tier
                    band["contacts_or_subscribers"] = (
                        "501-2,500 subscribers" if slug == "campaign-monitor"
                        else f"Up to {tier:,} subscribers (additional verified "
                             f"band; the starting band is a separate row)")
                    rows.append(row(**band, billing=billing, price_usd=price,
                                    price_unit="per_month",
                                    verification_status=status,
                                    antenna_notes=antenna,
                                    last_antenna_check=checked))
                checks.append(f"{t['name']} {plan}: {len(bands)} additional "
                              f"2026-12-20 tier rows asserted against the site price note")
    return rows, checks, data


def adjacent_rows(site):
    src = (site / "email-tool-vs-all-in-one" / "index.html").read_text(encoding="utf-8")
    text = plain(src)
    for needle in ("verified December 16, 2026", "2 months free",
                   "$0.675 per 1,000 emails", "$0.00747 per segment",
                   "$1.15 per month", "$2.50 per 1,000 checks",
                   "no transaction fees"):
        assert needle in text, f"trial page no longer states: {needle}"
    parser = TableParser()
    parser.feed(src)
    systeme, ghl = parser.tables[0], parser.tables[1]
    assert systeme[0][0] == "Plan" and "Contacts" in systeme[0], systeme[0]
    assert "Sub-accounts" in ghl[0], ghl[0]
    rows = []

    free_caps = ("Free plan: up to 2,000 contacts, unlimited email sends, "
                 "3 sales funnels, 1 course, 1 blog, 1 custom domain, "
                 "1 automation rule, 1 email campaign, 500 students.")
    for plan, price, contacts, sends, extra in systeme[1:]:
        billing = "free" if money(price) == 0 else "monthly"
        status, antenna, checked = status_for("systeme-io", plan, billing)
        notes = extra + ". No transaction fees on sales."
        if billing == "monthly":
            notes += (' Annual billing takes two months off the yearly total '
                      '(the pricing page\'s "2 months free" offer); no annual '
                      'total is recorded here, because none was verified as '
                      'a stated figure. Passing the contact limit upgrades a '
                      'paid account to the next plan automatically after a '
                      'three-day warning.')
        rows.append(row(
            tool="Systeme.io", tool_slug="systeme-io",
            dataset_scope="adjacent_all_in_one", plan=plan, billing=billing,
            price_usd=money(price), price_unit="per_month",
            pricing_model="Per contact count (all-in-one: funnels, email, courses, website)",
            contacts_or_subscribers_tier=TIERS.get(("systeme-io", plan), ""),
            contacts_or_subscribers=(contacts + " contacts" if "Unlimited" not in contacts else "Unlimited contacts"),
            send_limits="Unlimited email sends" if sends == "Unlimited" else sends,
            users="", free_plan_available="true", free_plan_caps=free_caps,
            source_url="https://systeme.io/pricing",
            verified_date="2026-12-16", verification_status=status,
            antenna_notes=antenna, last_antenna_check=checked,
            tool_billing_notes="Annual billing takes two months off the yearly total. Email sends are unlimited on every plan and there are no transaction fees on sales.",
            price_note="Monthly billing, as tabled at https://saasstackreview.com/email-tool-vs-all-in-one/ (Systeme.io official pricing page, verified 2026-12-16).",
            notes=notes))

    usage = (" Usage is billed separately from a prepaid wallet on every plan "
             "(official rates verified 2026-12-16, not re-read 2026-12-18): "
             "email sending $0.675 per 1,000 emails, incoming and outgoing "
             "alike; optional email verification $2.50 per 1,000 checks; "
             "SMS in the US and Canada $0.00747 per segment plus carrier "
             "fees; local phone number $1.15 per month.")
    for plan, price, subs, contacts_users, notes in ghl[1:]:
        status, antenna, checked = status_for("gohighlevel", plan, "monthly")
        rows.append(row(
            tool="GoHighLevel", tool_slug="gohighlevel",
            dataset_scope="adjacent_all_in_one", plan=plan, billing="monthly",
            price_usd=money(price), price_unit="per_month",
            pricing_model="Per sub-account count + metered usage (all-in-one CRM/agency platform)",
            contacts_or_subscribers_tier="",
            contacts_or_subscribers=f"{contacts_users} contacts; {subs} sub-accounts",
            send_limits="Metered, not included in the plan price (see notes)",
            users="Unlimited users", free_plan_available="false",
            free_plan_caps="No free plan; plans start at $97/month with a 14-day free trial.",
            source_url="https://www.gohighlevel.com/pricing",
            verified_date="2026-12-16", verification_status=status,
            antenna_notes=antenna, last_antenna_check=checked,
            tool_billing_notes="Phone numbers, SMS, emails sent and premium AI usage are charged separately, on top of the subscription, from a prepaid wallet.",
            price_note="Monthly billing, as tabled at https://saasstackreview.com/email-tool-vs-all-in-one/ (GoHighLevel official pricing page and help center, verified 2026-12-16). No annual price is recorded, because none was verified.",
            notes=notes + "." + usage))
    return rows


def history_rows(site):
    src = (site / "price-change-history" / "index.html").read_text(encoding="utf-8")
    events = []
    timeline = re.search(r'<ul class="timeline">(.*?)</ul>', src, re.S).group(1)
    for li in re.findall(r"<li>(.*?)</li>", timeline, re.S):
        dates = plain(re.search(r'<span class="t-date">(.*?)</span>', li, re.S).group(1))
        observed = re.search(r"Observed (\d{4}-\d{2}-\d{2})", dates).group(1)
        eff = re.search(r"Effective (\d{4}-\d{2}-\d{2})", dates)
        tool = plain(re.search(r"<strong>(.*?)</strong>", li, re.S).group(1))
        body = plain(li.split("</strong>", 1)[1])
        m = re.match(r"\(([^)]+)\)\.\s*(.*)", body, re.S)
        change_type, rest = m.group(1), m.group(2)
        change, _, source = rest.partition(" Source: ")
        events.append({
            "date_observed": observed,
            "date_effective": eff.group(1) if eff else "",
            "tool": tool, "change_type": change_type,
            "change": change.strip(), "source": source.strip(),
            "log_url": SITE_URL + "price-change-history/",
        })
    parser = TableParser()
    parser.feed(src)
    coverage = [{"tool": (r[0][1:] if len(r[0]) > 1 and r[0][0].isupper() and r[0][0] == r[0][1].upper() else r[0]),  # drop the site's icon letter
                 "monitored_since": r[1],
                 "recorded_events_in_our_log": r[2],
                 "log_url": SITE_URL + "price-change-history/"}
                for r in parser.tables[0][1:]]
    assert len(coverage) == 14, coverage
    return events, coverage


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            out = dict(r)
            if isinstance(out.get("price_usd"), (int, float)):
                out["price_usd"] = f"{out['price_usd']:.2f}"
            w.writerow({f: out.get(f, "") for f in fields})


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(here / "../../files/free-site"))
    ap.add_argument("--out", default=str(here))
    args = ap.parse_args()
    site, out = Path(args.site).resolve(), Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    core, checks, data = core_rows(site)
    rows = core + adjacent_rows(site)
    events, coverage = history_rows(site)

    write_csv(out / "pricing.csv", rows, FIELDS)
    write_csv(out / "price-change-history.csv", events,
              ["date_observed", "date_effective", "tool", "change_type",
               "change", "source", "log_url"])
    write_csv(out / "monitoring-coverage.csv", coverage,
              ["tool", "monitored_since", "recorded_events_in_our_log", "log_url"])

    def typed(r):
        r = dict(r)
        r["price_usd"] = r["price_usd"] if isinstance(r["price_usd"], (int, float)) else None
        r["contacts_or_subscribers_tier"] = r["contacts_or_subscribers_tier"] or None
        r["free_plan_available"] = r["free_plan_available"] == "true"
        for k, v in r.items():
            if v == "":
                r[k] = None
        return r

    payload = {
        "dataset": "Email marketing and CRM tool pricing, verified on official vendor pages",
        "publisher": "SaaS Stack Review",
        "site": SITE_URL,
        "contact": "hello@saasstackreview.com",
        "license": "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)",
        "attribution": "Pricing data: SaaS Stack Review (https://saasstackreview.com/), with the verification date of each figure.",
        "built_from": [
            "https://saasstackreview.com/pricing-database/ (14 tools)",
            "https://saasstackreview.com/email-tool-vs-all-in-one/ (Systeme.io, GoHighLevel)",
            "https://saasstackreview.com/price-change-history/",
        ],
        "site_database_verified_on": data.get("verifiedOn"),
        "snapshot_date": SNAPSHOT_DATE,
        "last_antenna_check": RENDERED_DATE,
        "antenna_run": ANTENNA_DATE + " (text extraction, 16/16 official pages)",
        "rendered_follow_up": RENDERED_DATE + " (rendered-page / official-file checks of the six JavaScript-rendered price sets, HubSpot Starter, and AWeber / GetResponse plan display; logged out, from Japan, USD where offered)",
        "currency": "USD",
        "note": ("Every price was read on the vendor's own pricing or help "
                 "pages on the verified_date of its row. verification_status "
                 "and last_antenna_check are per row: the 2026-12-20 follow-up "
                 "re-read the six JavaScript-rendered price sets and produced "
                 "no confirmed vendor price change, and rows it did not touch "
                 "keep their 2026-12-18 status. Empty prices are custom, "
                 "not shown, or unverified -- never estimated. Regional "
                 "displays are labelled and kept separate from reference "
                 "figures. See README.md for column "
                 "definitions and known limitations."),
        "records": [typed(r) for r in rows],
        "price_change_history": events,
        "monitoring_coverage": coverage,
    }
    (out / "pricing.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    from collections import Counter
    print(json.dumps({
        "rows": len(rows),
        "core_rows": len(core),
        "tools": len({r['tool_slug'] for r in rows}),
        "core_tools": len({r['tool_slug'] for r in core}),
        "plans": len({(r['tool_slug'], r['plan']) for r in rows}),
        "by_scope": dict(Counter(r['dataset_scope'] for r in rows)),
        "by_billing": dict(Counter(r['billing'] for r in rows)),
        "by_status": dict(Counter(r['verification_status'] for r in rows)),
        "by_verified_date": dict(Counter(r['verified_date'] for r in rows)),
        "by_last_check": dict(Counter(r['last_antenna_check'] for r in rows)),
        "empty_prices": [f"{r['tool']} / {r['plan']} / {r['billing']}"
                         for r in rows if r['price_usd'] == ""],
        "events": len(events), "coverage": len(coverage),
        "reconciliations": checks,
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
