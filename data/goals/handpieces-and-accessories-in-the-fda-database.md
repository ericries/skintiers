---
aliases:
- Handpiece FDA clearance
- Does this applicator have its own 510(k)
- Why a device part has no FDA record
- Accessories and 510(k) clearance
analyzed: '2026-12-28'
assurance: sonnet
name: Looking Up a Handpiece or Attachment in the FDA Database
slug: handpieces-and-accessories-in-the-fda-database
status: published
type: goal
updated: '2026-12-28'
---

Searching a device part by name and finding nothing is the most common way to reach a wrong conclusion about a cosmetic device. A handpiece, applicator or clip-on head may be covered by the clearance of the system it plugs into, may hold a clearance of its own, or may be sold under a marketing name that appears in no FDA record at all. The three look identical from a search box.

## The Evidence

**A part with no clearance of its own, because the system carries it.** openFDA lists 23 510(k) clearances with Sciton as the applicant and not one of them names ZoomScan, the scanner handpiece sold with its lasers.[^openfda] The device names in that set are platform names: PROFILE MULTI-PLATFORM SYSTEM, JOULE MULTI-PLATFORM SYSTEM, and in the most recent filing, JOULE 1064nm System and Accessories.[^openfda] The last of those says the quiet part out loud. Accessories go through with the system, so the part never gets its own record. The full treatment is on [[sciton-zoomscan]].

**A part that does hold its own clearance.** The [[nuface-trinity-plus-wrinkle-reducer|NuFACE Trinity+ Wrinkle Reducer]] is a clip-on LED head with its own 510(k), K212947, and that clearance names wrinkle reduction. So the opposite case is real too, and it matters: here the part's claim was reviewed as the part.

**A part whose claim exists but is narrower than the marketing.** On [[pollogen-geneo-x-elite|Geneo X Elite]], the OxyGeneo applicator is cleared "to provide massage by a mechanical vibration of an electrically powered applicator", which is a claim about vibration rather than about skin. The record exists; what it authorises is smaller than the category's advertising.

> Bottom line: absence of a part name proves nothing, and presence of one proves less than it looks. Search the APPLICANT, read the device names you get back, and then read what the matching file actually claims.

## How to check one

Query openFDA's 510(k) endpoint by applicant rather than by the name on the box, because the name on the box is a marketing decision and the applicant is a legal entity. If the part name does not appear, look for a system name that would plausibly contain it, and check whether the device name itself says "and Accessories". If it does appear, read the indication rather than stopping at the K number, which is the mistake [[fda-approved-vs-cleared-skincare]] exists to prevent.

Two companion traps are worth knowing before searching. One applicant often sells under several shelf brands, so the brand you are holding may not be the name on any filing, which is set out on [[one-fda-applicant-several-shelf-brands]]. And a clearance that exists may publish nothing useful about dose or output, which is ranked on [[home-led-devices-by-what-the-file-publishes]].

## See Also

[[fda-approved-vs-cleared-skincare]], [[one-fda-applicant-several-shelf-brands]], [[home-led-devices-by-what-the-file-publishes]], [[sciton-zoomscan]], [[nuface-trinity-plus-wrinkle-reducer]], [[pollogen-geneo-x-elite]], [[home-use-skincare-devices-by-evidence]].

## Sources

[^openfda]: openFDA device/510k API, query `applicant:"Sciton"`, accessed 2026-12-29. Returns 23 clearances, and a search of every returned device name for the string "zoom" returns nothing. Device names in the set include "PROFILE MULTI-PLATFORM SYSTEM" (K081352), "JOULE MULTI-PLATFORM SYSTEM" (K101916) and "JOULE 1064nm System and Accessories" (K251077). The ZoomScan case, including what the handpiece is sold as and why its absence is not evidence that it is uncleared, is recorded on [[sciton-zoomscan]]. https://api.fda.gov/device/510k.json?search=applicant:%22Sciton%22 (accessed 2026-12-29)