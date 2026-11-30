---
aliases:
- Mentax
- Mentax cream
- Mentax-TC
- Butenafine hydrochloride 1% cream (prescription)
analyzed: '2026-11-30'
assurance: sonnet
brand: Mentax
category: Treatments
image_unresolvable: no current drug listing or SPL label exists for this product in
  openFDA, so there is no brand or label artwork to attach; incidecoder is an INCI
  database and does not cover prescription drugs
name: Mentax (butenafine hydrochloride 1% cream, prescription)
slug: mentax-butenafine-1-cream
status: published
type: product
updated: '2026-11-30'
---

## Summary

The prescription presentation of [[butenafine]], the same active and the same 1% strength as the over-the-counter [[lotrimin-ultra-butenafine-1-cream|Lotrimin Ultra]]. **Bottom line:** it is a page about something you cannot currently get. Three Mentax applications sit in Drugs@FDA, two of them marked Discontinued, and butenafine has no prescription drug listing and no current label in the FDA's own databases.[^fda] The molecule is graded `good` on its own page; the practical answer for a reader is that it now reaches people over the counter.

> **A prescription route that has effectively closed.** Butenafine entered the US as a prescription cream, Mentax, under NDA 020524 in the 1990s. Today a search of the FDA's drug listing directory for butenafine returns 23 records, every one of them either an over-the-counter product or a bulk ingredient, and not one of them Mentax.[^fda] A search of the label database for a prescription butenafine product returns nothing at all.[^fda]

## The Rubric

- **Approval basis: three NDAs, which is the one thing that is unambiguous.** Drugs@FDA lists `NDA020524` (sponsor returned as PHARMOBEDIENT, marketing status **Discontinued**), `NDA020663` (sponsor MYLAN BERTEK, marketing status **Prescription**) and `NDA021408` for MENTAX-TC (PHARMOBEDIENT, **Discontinued**), each for butenafine hydrochloride 1%.[^fda] So this was a reviewed new-drug application, not a monograph product, which is the distinction drawn on [[butenafine]].
- **Availability: the two databases disagree, and the listing directory is the one to believe.** One application still carries the marketing status Prescription in Drugs@FDA, yet there is no corresponding entry in the drug listing directory and no current label.[^fda] A marketing status in Drugs@FDA records the state of an application; an NDC listing records a product a labeler is actually offering. When they disagree, the absence of any NDC listing is the better guide to whether a reader can obtain it.
- **Composition: the label that would carry it is not there.** With no current label in the database, there is no ordered ingredient list, no vehicle, no package size and no price to quote here. The strength is the one composition fact Drugs@FDA carries: butenafine hydrochloride 1%.[^fda]
- **What the molecule does is not on this page.** Butenafine is a benzylamine antifungal and the trial evidence, the indications it has been studied for, and its grade all live on [[butenafine]]. Nothing is restated here.
- **For a reader, the OTC product is the same drug at the same strength.** [[lotrimin-ultra-butenafine-1-cream|Lotrimin Ultra]] declares butenafine hydrochloride 1%, the same active and strength these applications carry, and it has a current label with a cure claim and dosing. That page, not this one, is where a buying decision gets made.

## The Evidence

None is presented here, deliberately. There is no accessible label for this presentation and no product-specific trial to read, so every efficacy question routes to [[butenafine]], where the evidence is set out against its sources. A page about a product with no current listing can honestly report its regulatory record and nothing more.

## Common Marketing Claims

There are none to quarantine. With no current label and no listing, the brand is making no claims a reader could encounter.

## Where to Buy

Not available as far as these databases show. There is no NDC listing for Mentax, so no labeler is recorded as offering it, and two of its three applications are marked Discontinued.[^fda] Whether a compounding pharmacy or a non-US market still supplies butenafine on prescription was not checked and is not claimed either way.

## See Also

- [[butenafine]] for the molecule, its evidence and its grade
- [[lotrimin-ultra-butenafine-1-cream]] the over-the-counter presentation of the same active at the same strength
- [[athletes-foot]], [[tinea-cruris-jock-itch]] and [[tinea-corporis-ringworm]] for the conditions butenafine is labelled against
- [[fda-approved-vs-cleared-skincare]] for what an NDA means next to a monograph

## Sources

[^fda]: US Food and Drug Administration, openFDA, three endpoints queried 2026-11-30. (1) Drugs@FDA (`https://api.fda.gov/drug/drugsfda.json`), searched on `products.brand_name:"MENTAX"`, returned three applications: NDA020524, sponsor returned as PHARMOBEDIENT, product MENTAX, marketing status Discontinued, butenafine hydrochloride 1%; NDA020663, sponsor MYLAN BERTEK, product MENTAX, marketing status Prescription, butenafine hydrochloride 1%; and NDA021408, sponsor PHARMOBEDIENT, product MENTAX-TC, marketing status Discontinued, butenafine hydrochloride 1%. A separate search on `openfda.brand_name:"Mentax"` returned NOT_FOUND, which is why the brand-name field is not relied on here. (2) The NDC directory (`https://api.fda.gov/drug/ndc.json`), searched on `active_ingredients.name:"Butenafine Hydrochloride"`, returned 23 records: 17 HUMAN OTC DRUG under ANDA, 4 HUMAN OTC DRUG under NDA, and 2 BULK INGREDIENT. A case-insensitive check of the brand_name field across all 23 found no occurrence of Mentax, and no record carried product type HUMAN PRESCRIPTION DRUG. (3) The label endpoint (`https://api.fda.gov/drug/label.json`), searched on `openfda.generic_name:"butenafine hydrochloride" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"`, returned NOT_FOUND. SCOPE: these are federal database records as they stood on this date. They establish that no current US drug listing or label for a prescription butenafine product was returned, and NOT that the product never existed, is unavailable from a compounding pharmacy, or is unavailable outside the United States, none of which was checked. All three endpoints are primary FDA sources, so no source-cache entry is required.