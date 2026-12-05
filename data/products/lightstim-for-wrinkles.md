---
aliases:
- LightStim for Wrinkles
- Light for Wrinkles
- K120775
- K101190
analyzed: '2026-12-04'
assurance: sonnet
brand: LightStim
category: Devices
image_unresolvable: 'incidecoder MISSes (it is an INCI database and does not cover
  devices) and lightstim.com returns a 403 Cloudflare interstitial of 12,543 bytes,
  which is a bot-block rather than data. The FDA file behind this page contains no
  product photograph. NOT established: that no retailer photo exists. Two guessed
  retailer SKU paths returned 404, and a failed URL guess is not evidence of absence,
  so that avenue is untested rather than exhausted. Apify was deliberately not spent:
  it is the only metered service here and a product photograph does not justify it,
  though a future tick with a real retailer URL in hand could resolve this cheaply.'
comparator: '[[pro-x-otc-5-la-lumiere-wrinkle-mask]], the one LED filing on this site
  that ran a placebo-controlled trial. This one ran a trial too, which is already
  unusual for the category, but with every participant on the device and nobody on
  a sham'
grades:
- effect: unknown
  evidence: preliminary
  note: 'cosmetic: the file reports an 8-week trial in 40 participants scored on the
    Fitzpatrick Wrinkle Scale, with the average falling from 5.73 to 4.54. There was
    no control group, no randomisation and no sham arm, so the 1.19-point move cannot
    be separated from rater expectation or from regression toward the mean. Publishing
    a trial at all puts this filing ahead of most of the category; publishing an uncontrolled
    one is why the effect stays unknown rather than modest'
  use: Softening full-face wrinkles (cosmetic)
name: LightStim for Wrinkles (K120775, the clearance that is a rename of its own predicate)
slug: lightstim-for-wrinkles
status: published
type: product
updated: '2026-12-04'
---

An over-the-counter LED wrinkle device whose 2012 clearance is, by its own account, a renaming exercise. **Bottom line:** the Summary publishes a power output and four wavelengths, which most of this category does not, and it reports an 8-week clinical study, which almost none of it does. Both are worth crediting. But the study has no control arm, and the clearance itself adds no new testing: it is the same device under a new name.

> **The filing says so in its own words.** Under Substantial Equivalency it states that the device "is a new name for the predicate device" named as Light for Wrinkles, K101190.[^k120775] That is also why the FDA index and the box disagree: openFDA lists the device name as "LIGHT FOR WRINKLES" while the Summary and the retail product say LightStim.[^openfda] A reader checking the K number against the index should expect the older name.

## Summary

Cleared 2012-06-04 as K120775, applicant LED Intellectual Properties, LLC, product code OHS, filed with a Summary rather than a Statement.[^openfda] The indication is an "Over-The-Counter handheld device intended for the use in the treatment of full-face wrinkles".[^k120775]

**What it publishes, and this is the creditable part.** The Summary describes "a hand-held device with a power output of 65mW/cm2" and an LED array of "605nm, 630nm, 660nm, and 855nm wavelength".[^k120775] A stated irradiance and a stated spectrum are the two things [[home-led-devices-by-what-the-file-publishes]] finds missing from most filings in this category.

**What it does not publish.** There is no energy dose. The words J/cm, irradiance and dose do not appear in the file at all, so the mW/cm2 figure cannot be converted into a per-session dose without a treatment time and area the Summary does not supply in those terms.[^k120775] [[led-dose-j-per-cm2-and-wavelength]] covers why that conversion is the number that matters.

## The Rubric

**Softening full-face wrinkles (cosmetic)**

- **Effect size: unknown.** An 8-week study in 40 participants used the Fitzpatrick Wrinkle Scale, scored 1 to 9. The average went from 5.73 at baseline to 4.54 after 8 weeks of treatment.[^k120775] That is a 1.19-point move on a 9-point scale, in a group where everyone received the device.
- **Evidence: preliminary.** The words randomised, placebo and sham appear nowhere in the file.[^k120775] Without a control arm there is nothing to compare the 1.19 points against, and wrinkle grading by a rater who knows everyone was treated is exactly the design that produces a change whether or not the device works.

## The Evidence

**The number that should give a reader pause is the follow-up.** The Summary reports "Further reduction to 4.2 on the scale was found at the 3-month follow-up after cessation of treatment".[^k120775] Wrinkles continuing to improve for three months after the device was put away is not what a treatment effect looks like. It is what a drifting measurement looks like, or a rater converging on a lower score over repeated visits. The firm offers it as supporting evidence; it reads better as a reason to doubt the scale.

**The indication was widened on an equivalence premise, not on a trial.** The Summary states the study was run "with the premise that" this device would deliver similar full-face results to the predicate, which it describes as having been "clinically tested for periorbital wrinkle reduction".[^k120775] So the predicate's evidence was for the eye area and the indication here is the whole face. [[periorbital-wrinkles]] is a narrower problem than full-face ageing, and the file does not bridge the two with data.

**A usability study is not an efficacy study, and this file contains both.** Fifty participants were tested against four goals, including "to determine if consumers could correctly self-select using the Packaging labeling only".[^k120775] All four were met. That is a genuine and useful finding about whether shoppers can judge if a device suits them, and it is separate from whether the device reduces wrinkles.

## Manufacturer Claims

This section is quarantined and discounted; these are the submitter's statements in a 510(k) Summary, which FDA does not verify.

**The efficacy claim.** The firm's stated conclusion is that the device "has proven efficacy in the treatment of full-face wrinkles".[^k120775] That is the applicant's characterisation of its own uncontrolled study, written into its own application. Clearance establishes substantial equivalence to an earlier device, which is a different question from whether the claim holds; [[fda-approved-vs-cleared-skincare]] sets out the difference.

## See Also

[[pro-x-otc-5-la-lumiere-wrinkle-mask]] [[home-led-devices-by-what-the-file-publishes]] [[home-led-light-therapy]] [[led-dose-j-per-cm2-and-wavelength]] [[periorbital-wrinkles]] [[fda-approved-vs-cleared-skincare]]

## Sources

[^openfda]: openFDA device/510k API, queried by k_number "K120775" on 2026-12-04. The record gives device name "LIGHT FOR WRINKLES", applicant "Led Intellectual Properties, LLC", decision date 2012-06-04, product code OHS and statement_or_summary "Summary". The index device name differs from the retail name, which the Summary itself explains as a renaming. https://api.fda.gov/device/510k.json?search=k_number:%22K120775%22 (accessed 2026-12-04)

[^k120775]: FDA 510(k) Summary for K120775, LED Intellectual Properties, LLC, retrieved as PDF from FDA's own document archive and text-extracted on 2026-12-04. THE EXTRACTION IS PARTLY GARBLED and quotations here are limited to spans that came through cleanly: the document renders the device name variously as "Lighitimn for Wrinkles" and "LightStimn", and K numbers appear with stray spaces as "K1 20775" and "K101l190", which is why no K number is quoted as a number inside a quoted phrase and the predicate is cited from the openFDA record instead. Quotes used, each verified against the extracted text: the indication "Over-The-Counter handheld device intended for the use in the treatment of full-face wrinkles"; "is a new name for the predicate device"; "a hand-held device with a power output of 65mW/cm2"; "605nm, 630nm, 660nm, and 855nm wavelength"; "to determine if consumers could correctly self-select using the Packaging labeling only"; "with the premise that"; "clinically tested for periorbital wrinkle reduction"; "Further reduction to 4.2 on the scale was found at the 3-month follow-up after cessation of treatment"; and "has proven efficacy in the treatment of full-face wrinkles". The trial figures 40 participants, 8 weeks, Fitzpatrick Wrinkle Scale 1 to 9, baseline 5.73 and 4.54 at week 8, and the usability figure of 50 participants, are read from the same text. ABSENCES CHECKED by case-insensitive search of the full extracted text and load-bearing for the grades above: the file contains no occurrence of J/cm, irradiance, dose, randomi, placebo or sham. https://www.accessdata.fda.gov/cdrh_docs/pdf12/K120775.pdf (accessed 2026-12-04)