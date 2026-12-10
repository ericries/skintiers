---
aliases:
- CurrentBody Skin LED Multi Light Therapy Mask
- CurrentBody Series 3
- LED Red Light Therapy Face Mask Series 3
- K260715
- MK-110D
analyzed: '2026-12-10'
assurance: sonnet
brand: CurrentBody
category: Devices
comparator: '[[currentbody-skin-led-light-therapy-mask-series-2]], the brand''s previous
  mask, whose file records one irradiance and one dose for the whole device where
  this one publishes a figure per wavelength'
grades:
- effect: unknown
  evidence: none
  note: 'health: this is a cleared indication, so the claim is on-label. But the summary
    states that "Clinical performance testing was not needed for this 510(k)", so
    nothing in the clearance measured an acne lesion. The general case for blue light
    is on [[home-led-light-therapy]]'
  use: Treating mild to moderate inflammatory acne (Mode 2, a cleared indication)
- effect: unknown
  evidence: none
  note: 'cosmetic: also a cleared indication and also unmeasured in the file. The
    brand''s own wrinkle figure is attributed to testing the file does not contain'
  use: Treating full face wrinkles (Mode 3, a cleared indication)
- effect: unknown
  evidence: none
  note: 'health: the odd one. This indication is about muscle and joint pain rather
    than skin, and the file supports it by equivalence to a light PANEL rather than
    to any face mask'
  use: Relieving minor muscle and joint pain, arthritis and muscle spasm (Mode 1,
    a cleared indication)
- effect: unknown
  evidence: none
  note: 'cosmetic: the clearance gives green light NO therapeutic purpose at all,
    describing Mode 4 as provided for comfort and relaxation only, while the brand
    page attaches a pigmentation percentage to the same 532nm'
  use: Green light for pigmentation (a brand claim, not a cleared indication)
image_unresolvable: Not attempted for this model. The brand site is a JavaScript application
  and the sibling Series 2 page records a 599 KB 404 body from a direct fetch plus
  one refused paid attempt; the FDA file contains no product photograph.
name: CurrentBody Skin LED Multi Light Therapy Mask (MK-110D)
slug: currentbody-skin-led-multi-light-therapy-mask
status: published
type: product
updated: '2026-12-10'
---

An over-the-counter LED face mask with six wavelengths and four modes, cleared by the FDA on 3 June 2026 under product code OHS.[^k260715] **Bottom line:** this file is unusually generous with numbers, publishing an irradiance for every wavelength in every mode plus a treatment time, which makes the dose computable; and it is unusually frank that none of it was tested on people.

> **"Clinical performance testing was not needed for this 510(k)."**[^k260715] The manufacturer's summary adds that the non-clinical testing "is sufficient to support that the device can be used safely and effectively".[^k260715] So every efficacy percentage in the marketing comes from somewhere other than the clearance.

## Summary

Six wavelengths, four modes, ten minutes a session, three to five times a week.[^k260715] The brand sells it as the Series 3 at $569.99 and up.[^brand]

**What the clearance actually permits**, mode by mode, is more specific than the marketing suggests:[^k260715]

- **Mode 1** (red 633nm, near-infrared 830nm and 1072nm) is for topical heating: temporary relief of minor muscle and joint pain, arthritis and muscle spasm, relieving stiffness, relaxing muscle tissue, and temporarily increasing local blood circulation. Not a skin claim.
- **Mode 2** (blue 415nm, red 633nm) is for mild to moderate inflammatory acne.
- **Mode 3** (yellow 590nm, near-infrared 830nm) is for full face wrinkles.
- **Mode 4** (green 532nm) is, in the file's own words, "provided for user comfort and relaxation purposes only".

The device is cleared for Fitzpatrick skin types I to IV.[^k260715] That excludes types V and VI, which is a limitation the brand page does not carry.

### Who actually makes it

The applicant is **The Beauty Tech Group, Ltd**, which is not any of the three contract manufacturers holding the brand's other clearances; whether and how it relates to CurrentBody.Com Ltd is not something these filings say.[^k260715][^clearances] The brand's history here is covered on [[currentbody]].

## The Rubric

**The dose is computable, which is rare.** The file gives an irradiance for each wavelength in each mode, and a treatment time of ten minutes for all modes:[^k260715]

| Mode | Wavelengths and irradiance | Dose at 10 minutes |
|---|---|---|
| 1 | 633nm 18, 830nm 13, 1072nm 7 mW/cm2 | 10.8, 7.8, 4.2 J/cm2 |
| 2 | 415nm 18, 633nm 26 mW/cm2 | 10.8, 15.6 J/cm2 |
| 3 | 590nm 15, 830nm 13 mW/cm2 | 9.0, 7.8 J/cm2 |
| 4 | 532nm 5 mW/cm2 | 3.0 J/cm2 |

Those J/cm2 figures are calculated here from the published irradiance and time, by the method on [[led-dose-j-per-cm2-and-wavelength]]; the file prints the inputs, not the doses. If the LEDs in a mode run together, the skin receives the sum of that mode's rows, which would be 22.8, 26.4, 16.8 and 3.0 J/cm2 respectively, but the file does not say they are simultaneous and that sum is this page's inference rather than its claim.

**What that comparison buys you.** The predecessor's file records a single 30 mW/cm2 intensity and a single 18 J/cm2 dose for the whole device.[^series2] This one is more granular and mostly lower per wavelength. A buyer can therefore check either mask against a published protocol, which is more than most of this category allows.

**The green mode is the tell.** Mode 4 carries no therapeutic indication in the clearance, yet the brand page lists green 532nm with "Appearance of pigmentation reduced by 4.1% in 8 weeks (with 100% of participants showing a reduction)".[^brand] Both statements can be true at once: a company may test a wavelength it did not ask the FDA to clear for anything. Note also that the 100% figure describes how many participants moved in the right direction, not how much they moved, and the amount quoted is 4.1 percent, the smallest number on that page.

**The pain indication rides on a body panel.** Mode 1's muscle, joint and circulation claims are supported by a tertiary predicate, the Lumaflex Panel, referenced specifically for the therapeutic heating indication.[^k260715] The two other predicates are face masks, one of them the brand's own earlier 4 in 1 Zone Facial Mapping Mask.[^k260715] A heating claim established on a panel is not evidence that a face mask relieves arthritis.

## The Evidence

There is none in the clearance, and the file says so. Non-clinical testing covered electrical safety, electromagnetic compatibility, photobiological safety, biocompatibility and battery safety, against IEC 60601-1:2020, IEC 60601-1-2, IEC 60601-2-83, IEC 62471:2006, IEC 62133-2:2017 and ISO 10993-5, ISO 10993-10 and ISO 10993-23.[^k260715] That is a real safety dossier and not an efficacy one.

Naming both IEC 62471:2006 and IEC 60601-2-83 puts this filing among the better-documented ones on [[home-led-devices-by-photobiological-standard]]. Whether the light does anything for skin at a modality level is argued on [[home-led-light-therapy]], and the trial literature behind it is quantified on [[led-dose-j-per-cm2-and-wavelength]].

## Common Marketing Claims

The brand page calls it an "FDA-cleared LED face mask for advanced anti-aging, clearing, and brightening" with "6 clinically proven wavelengths" and "750 LED bulbs".[^brand] The clearance is genuine. "Clinically proven" is the phrase to weigh against the file's own sentence that no clinical performance testing was needed.

Each wavelength carries its own percentage, each with its own attribution:[^brand]

- Red 633nm: "Appearance of skin brightness increased by 26.8% in 4 weeks", credited to SGS, 2024.
- Near-infrared 830nm: "Appearance of skin elasticity improved by 57.1% in 4 weeks", credited to SGS, 2024.
- Deep near-infrared 1072nm: "Appearance of wrinkles reduced by 37.1% in 8 weeks", credited to Independent Testing, 2026.
- Blue 415nm: "Appearance of spots reduced by 40%", credited to Goldberg & Russell, 2006.
- Green 532nm: pigmentation, as above.
- Yellow 590nm: "Appearance of redness reduced by 8.6% in 8 weeks (in participants with higher baseline redness)".

Three things are worth noticing without disputing any of them. Every claim is about the **appearance** of something. Two are credited to a testing company and three to "Independent Testing" with no author or journal, so none can be checked from the page. And the blue-light figure is credited to a third-party paper from 2006, twenty years before this device existed, which if accurate is evidence about blue light rather than about this mask.

**Price: $569.99 and up**, as listed on the brand's United States site on 2026-12-10.[^brand] That page does not print the model number MK-110D, so the identification rests on its matching six wavelengths, four modes and ten-minute session.

## Who it is for

Someone who wants the acne or wrinkle indication and accepts that the clearance measured neither. The dose numbers above are the honest reason to prefer this file to most: you can at least compare it to a published protocol. If you have Fitzpatrick V or VI skin, note that the clearance does not cover you.

## See Also

- [[currentbody-skin-led-light-therapy-mask-series-2]], the previous mask, and the comparison that shows what this file adds.
- [[currentbody-skin-rf]], the same brand's radiofrequency device.
- [[led-dose-j-per-cm2-and-wavelength]] for the arithmetic used above.
- [[home-led-light-therapy]] for whether any of this light works.

## Sources

[^k260715]: FDA 510(k) Summary and clearance letter for K260715, CurrentBody Skin LED Multi Light Therapy Mask, Model MK-110D. Applicant The Beauty Tech Group, Ltd. Received 2026-03-05, decision 2026-06-03, decision "Substantially Equivalent", Traditional 510(k), product code OHS (the summary's own table also lists OLP and ILY), regulation 21 CFR 878.4810, Class II, advisory committee General, Plastic Surgery. PDF downloaded from accessdata.fda.gov and text-extracted on 2026-12-10; quotations verified verbatim against that extraction: "Clinical performance testing was not needed for this 510(k)"; "is sufficient to support that the device can be used safely and effectively"; "provided for user comfort and relaxation purposes only"; and the Mode 1 to Mode 4 indication wording. Predicates per the summary: primary K251588 (LED Light Therapy Mask, models FCM902, FCM905, FCM906, FCM908, 11-001-RBMASK, FCM910; codes OHS, OLP); secondary K242593 (the brand's own LED 4 in 1 Zone Facial Mapping Mask); tertiary K260129 (Lumaflex Panel, models ZLD-05, ZLD-05A, ZLD-05APro), which the summary references to support the ILY therapeutic heating indication. THE IRRADIANCE AND TREATMENT-TIME FIGURES ARE REPORTED, NOT QUOTED: they sit in a six-column comparison table whose columns interleave under layout-preserving extraction, so no contiguous verbatim string spans a label and its value. They were read by column position from the Subject Device column, which gives Mode 1 as 633nm 18, 830nm 13 and 1072nm 7 mW/cm2, Mode 2 as 415nm 18 and 633nm 26, Mode 3 as 590nm 15 and 830nm 13, Mode 4 as 532nm 5, and Treatment Time as all modes 10 minutes, 3 to 5 times per week. Wavelength tolerances elsewhere in the file are given as plus or minus 1.5nm except 1072nm at plus or minus 8nm. The J/cm2 values in the table above are calculated on this page from those inputs. https://www.accessdata.fda.gov/cdrh_docs/pdf26/K260715.pdf (accessed 2026-12-10)

[^brand]: CurrentBody United States product page, titled "LED Red Light Therapy Face Mask: Series 3", fetched and cached on 2026-12-10 (research-cache/web/e86842fd5089ba2b.md); every quotation above was string-matched against that cached text. Price shown as "from $569.99". The page states 750 LED bulbs, four preset modes and ten-minute sessions, and names the same six wavelengths as the FDA file. It does NOT contain the model number MK-110D, nor any occurrence of mW/cm2 or J/cm2, each checked by string search of the extracted page text, so the brand publishes no irradiance or dose figure while its own FDA file does. The per-wavelength percentages and their attributions (SGS 2024, Independent Testing 2026, Goldberg & Russell 2006) are reproduced as the page gives them; none of the underlying reports was retrieved or assessed here. https://www.currentbody.us/products/currentbody-skin-led-multi-light-mask (accessed 2026-12-10)

[^clearances]: openFDA device 510(k) API, queried 2026-12-10 for k_number K260715, returning applicant "The Beauty Tech Group, Ltd.", device name "CurrentBody Skin LED Multi Light Therapy Mask (MK-110D)", product code OHS, date received 2026-03-05, decision date 2026-06-03, decision "Substantially Equivalent", statement or summary "Summary", advisory committee "General, Plastic Surgery". The fuller enumeration of CurrentBody-branded clearances across applicants is carried on [[currentbody-skin-led-light-therapy-mask-series-2]] rather than repeated here. https://api.fda.gov/device/510k.json (accessed 2026-12-10)

[^series2]: The 30 mW/cm2 intensity and 18 J/cm2 dose figures for the predecessor are carried and sourced on [[currentbody-skin-led-light-therapy-mask-series-2]], including the caveat that its comparison table interleaves labels and values and that an earlier draft of that page misassigned its LED-count row to intensity. They are referenced here rather than re-quoted so the finding keeps one home. https://www.accessdata.fda.gov/cdrh_docs/pdf25/K250966.pdf (accessed 2026-11-17)