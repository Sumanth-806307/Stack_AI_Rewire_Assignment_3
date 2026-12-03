
# UC2 Feasibility Memo: Ice-cream sales, hot days and public holidays

Client: Valdena Gelato Shop (fictional, northern Italy)
As-of date: 2026-10-15
Discovery run: generated 2026-11-28 (model output, reviewed here)

## 1. Executive summary

**Verdict: feasible with conditions. No must need is unmet, but two of the three must needs depend on approvals or fixes that have not happened yet.**

Facts that drive the verdict:

1. **N1 (daily sales by product) is met with conditions.** The only source is `internal.sales.daily_by_product`. It covers both windows at daily grain. Access is restricted and needs Retail Operations approval. No sample has been taken.
2. **N2 (code mapping across the 2024 change) is only partly met.** No mapping table exists. Codes ending in "L" were replaced on 2024-04-01. The only fallback is matching by product name, and some names are not unique. A validated crosswalk must come from Retail Operations.
3. **N3 (daily max temperature) is met with conditions.** Open-Meteo archive returns daily `temperature_2m_max` for both windows in probes. Two major flags apply: the reanalysis upstream licence (Copernicus C3S) is unresolved, and the register says "no Legal sign-off needed" while policy says otherwise. The shop location is not yet set.
4. **The history window has a known gap.** Sales have no rows for 2024-02-05 to 2024-03-10 (wiki `till_migration_2024`). The catalog does not show this gap. Those days must be treated as missing, not zero.
5. **N4 and N5 are "should" needs and cannot make the verdict "not feasible".** N4 (Nager.Date holidays) has a blocker-level licence gap, which Legal must resolve. N5 (shop calendar) is access-pending and has an undocumented schema.

## 2. Need coverage

| Need ID | Need | Priority | Status | Best source(s) | Gap |
|---|---|---|---|---|---|
| N1 | Daily ice-cream sales by product | must | met with conditions | internal.sales.daily_by_product | Retail Operations access approval needed. 2024-02-05 to 2024-03-10 is missing. Not sampled. |
| N2 | Product code mapping before and after 2024 change | must | partially met | internal.sales.daily_by_product; internal.sales.products | No mapping table. Name-based matching only, and names are not unique. Crosswalk needed from Retail Operations. |
| N3 | Daily maximum temperature | must | met with conditions | api.open_meteo_archive | Shop location not set. Full-range gaps unverified. Legal must confirm production use and the C3S upstream licence. |
| N4 | Public holidays in Italy | should | met with conditions | api.nager_public_holidays | Licence unknown. 2025 not probed. Regional patron days not verified as absent. |
| N5 | Shop opening days and local events | should | partially met | internal.store.calendar | Access pending. Closed-day coding unknown. No closure reason. Completeness unverified. |

## 3. Source assessments

Order: sources with conditions, ranked by how much they serve the must needs. No source is rated plain "feasible". No source is "not feasible".

### internal.sales.daily_by_product
- **What it is:** Till-system table of units sold and revenue in euros, per product code, per day. About 310,000 rows. Catalog temporal coverage starts 2022-01-01 with end null. Owner: Retail Operations. Licence: internal.
- **Verdict:** feasible with conditions. Serves N1 and N2.
- **Key flags:**
  - ACC-RESTRICTED (major, rule): auth required, classification confidential. Access is by request to Retail Operations.
  - INT-JOIN-KEY-MISMATCH (major, judgement): wiki `product_codes_2024` (last edited 2024-04-02) says codes changed on 2024-04-01 and no mapping table exists.
  - GOV-CATALOG-WIKI-CONFLICT (major, judgement): the catalog shows no gap, but wiki `till_migration_2024` (last edited 2024-03-12) says there are no sales or rows for 2024-02-05 to 2024-03-10.
- **Conditions:** Retail Operations approves access. Crosswalk or validated name-based mapping supplied. Catalog coverage note corrected and gap treated as missing. Closed-day row convention and sign of units confirmed by a controlled sample. VAT status of revenue clarified (not needed for unit counts).

### api.open_meteo_archive
- **What it is:** Gridded historical weather reanalysis, daily values for any latitude and longitude. Daily `temperature_2m_max` (°C) profiled. Values come from a model grid cell, not a weather station. Licence per catalog: CC BY 4.0. Owner: Open-Meteo (open-source project).
- **Verdict:** feasible with conditions. Serves N3.
- **Key flags:**
  - LIC-MIXED (major, rule): the licence page says API data are CC BY 4.0, but the reanalysis upstream is Copernicus C3S with separate terms. The upstream of the historical archive is not stated.
  - DQ-METADATA-CONTRADICTION (major, judgement): the register says "not_required_open_data" with production approved. The register policy says production use of external data needs Legal sign-off. The record's own quality notes say Legal should confirm before production use.
  - LIC-ATTRIBUTION (minor, rule): attribution "Weather data by Open-Meteo.com" with a link is required wherever data is displayed.
  - FRS-METADATA-DATE-MISLEADING (minor, judgement): the licence page Last-Modified header (28 Nov 2026) is after the as-of date. The record treats the page date as unreliable. This concerns the page, not the data period.
- **Conditions:** Legal confirms the upstream licence and production approval. Attribution added. Shop location set in `decisions.md` and the Lisbon default overridden. Full ranges checked for gaps. Reanalysis model and resolution confirmed from docs.
- **Probe evidence:** 2023-06-01 to 2023-06-03 and 2026-03-29 to 2026-03-31 returned data. Full ranges were not checked.

### api.nager_public_holidays
- **What it is:** REST API of national public holidays by year and country code. Holiday-date grain, with name, local name, fixed and global flags, and counties. Probed for IT: 2023, 2024 and 2026 returned HTTP 200 with 13, 13 and 14 records. 2025 not probed. Refresh cadence not stated. Licence and owner: null.
- **Verdict:** feasible with conditions. Serves N4 only.
- **Key flags:**
  - LIC-UNKNOWN (blocker, rule): no licence established. Licence name null and commercial use "unknown". The only licence text found is MIT, for the code repository, not the data. The register says "not_required_open_data" with prototyping and production approved.
  - DQ-METADATA-CONTRADICTION (major, judgement): register approval conflicts with the documented licence position. Declared missing values is null.
- **Conditions:** Legal confirms the data licence and commercial-use permission, and the attribution text. Analyst checks whether regional or local patron days are omitted, since only national holidays are assumed. Analyst probes 2025 and confirms record count and Easter Monday handling. Calendar treated as a static reference with cadence documented.
- **Why not a blocker overall:** N4 is a "should" need, so the licence blocker cannot make the verdict "not feasible". It does block plain "feasible".

### internal.store.calendar
- **What it is:** Warehouse table of shop opening days, closures and local events. Daily grain from 2022-01-01. Catalog end null. Refreshed weekly, last refreshed 2026-10-10. About 1,500 rows. Owner: Store Operations. Licence: internal.
- **Verdict:** feasible with conditions. Serves N5 only.
- **Key flags:**
  - ACC-RESTRICTED (major, rule): auth required, classification internal. Access is open to analytics roles on request. Reachability not tested.
  - DQ-UNDOCUMENTED-SCHEMA (major, judgement): catalog lists three columns (calendar_date, is_open, event_name). No closure reason, no event dates or locations, no wiki page. The catalog does not say whether closed days are stored as rows with is_open=false or omitted.
  - Completeness: about 1,500 rows against roughly 1,740 days from 2022-01-01 to 2026-10-10. Completeness is unverified.
- **Conditions:** Analytics access approved. Closed-day storage confirmed and whether the 2024 till-replacement days are flagged. Row count reconciled. Shop municipality confirmed so local events can be judged.

### internal.sales.products
- **What it is:** Product master listing current product codes, names and categories. About 64 rows. Static, refreshed on change. Last metadata update 2025-03-31. Owner: Retail Operations. Licence: internal.
- **Verdict:** feasible with conditions. Serves N2 as a reference only. It cannot meet N2 alone.
- **Key flags:**
  - INT-NO-JOIN-KEY (major, judgement): holds only codes in use after the 2024 change. No pre-2024 codes and no mapping table. Wiki `product_codes_2024` says the same.
- **Conditions:** Use as a current-code name and category lookup only. Any old-to-new mapping must come from Retail Operations. Retail Operations confirms whether codes changed after the 2025-03-31 refresh.

## 4. Red-flag register

| Source ID | Code | Severity | Evidence | Raised by |
|---|---|---|---|---|
| api.nager_public_holidays | LIC-UNKNOWN | blocker | Licence name null, commercial use unknown. Only MIT licence found, for the code repo. | rule |
| api.nager_public_holidays | DQ-METADATA-CONTRADICTION | major | Register "not_required_open_data" and production approved, but documented licence position and quality notes say Legal sign-off needed. | judgement |
| api.open_meteo_archive | LIC-MIXED | major | API data CC BY 4.0. Reanalysis upstream is C3S with separate terms. Historical archive upstream not stated. | rule |
| api.open_meteo_archive | DQ-METADATA-CONTRADICTION | major | Register approves production under "not_required"; register policy requires Legal sign-off for production external data. | judgement |
| api.open_meteo_archive | LIC-ATTRIBUTION | minor | Attribution text and link required wherever data is displayed. | rule |
| api.open_meteo_archive | FRS-METADATA-DATE-MISLEADING | minor | Licence page date (28 Nov 2026) is after the as-of date. Concerns the page, not the data. | judgement |
| internal.sales.daily_by_product | ACC-RESTRICTED | major | Auth required, confidential. Request to Retail Operations. | rule |
| internal.sales.daily_by_product | INT-JOIN-KEY-MISMATCH | major | Codes ending in L replaced on 2024-04-01. No mapping table. Name matching has non-unique names. | judgement |
| internal.sales.daily_by_product | GOV-CATALOG-WIKI-CONFLICT | major | Catalog coverage starts 2022-01-01, end null, with no gap shown. Wiki says no rows 2024-02-05 to 2024-03-10. | judgement |
| internal.sales.products | INT-NO-JOIN-KEY | major | Current codes only. No pre-2024 codes or mapping. | judgement |
| internal.store.calendar | ACC-RESTRICTED | major | Auth required, internal. Reachability not tested. | rule |
| internal.store.calendar | DQ-UNDOCUMENTED-SCHEMA | major | Three columns only. Closed-day storage unknown. No wiki. | judgement |

## 5. Conditions and owners

| Condition | Source(s) | Who can resolve it | Blocking which need |
|---|---|---|---|
| Approve analytics access before any query | internal.sales.daily_by_product | Retail Operations | N1, N2 |
| Supply or validate old-to-new code crosswalk, handling non-unique names | internal.sales.daily_by_product; internal.sales.products | Retail Operations (named steward in catalog) | N2 |
| Correct catalog coverage note; treat 2024-02-05 to 2024-03-10 as missing | internal.sales.daily_by_product | Retail Operations | N1, N2 |
| Confirm closed-day rows and units sign or null convention by controlled sample | internal.sales.daily_by_product | Retail Operations | N1 |
| Confirm whether codes changed after 2025-03-31 | internal.sales.products | Retail Operations | N2 |
| Confirm Open-Meteo upstream licence and production approval | api.open_meteo_archive | Legal | N3 |
| Set shop location (lat, lon, timezone) in decisions.md; record as assumption | api.open_meteo_archive | client; analyst | N3 |
| Verify full history and recent ranges for gaps; read docs for model and resolution | api.open_meteo_archive | analyst | N3 |
| Add Open-Meteo attribution wherever data is displayed | api.open_meteo_archive | analyst / report owner | N3 (display only) |
| Confirm Nager.Date licence, commercial use and attribution | api.nager_public_holidays | Legal | N4 |
| Check regional and local patron days; probe 2025; confirm Easter Monday handling | api.nager_public_holidays | analyst | N4 |
| Document refresh cadence for holiday calendar | api.nager_public_holidays | analyst | N4 (minor) |
| Obtain analytics-role access to calendar | internal.store.calendar | Store Operations (named steward in catalog) | N5 |
| Confirm closed-day storage and whether 2024 till-replacement days are flagged | internal.store.calendar | Store Operations | N5 |
| Reconcile about 1,500 rows with about 1,740 expected days | internal.store.calendar | Store Operations | N5 |
| Confirm shop municipality | internal.store.calendar | client | N5 |

## 6. Recommended next steps

1. **Raise access requests now.** Send one request each to Retail Operations (sales table) and Store Operations (calendar). Reachability of the calendar is untested. Access is the first gate for N1, N2 and N5.
2. **Send Legal one combined review request.** Cover the Open-Meteo upstream licence and production approval (N3), and the Nager.Date licence and attribution (N4). Flag the register-versus-policy conflict in both cases. This is the second gate for N3.
3. **Decide and record the shop location.** Choose a municipality the client can justify, record it in `decisions.md`, and then set the Open-Meteo coordinates. Note that the probe point used in discovery was Milan, which is a probe only and not a chosen location.
4. **Ask Retail Operations for the crosswalk.** Request a validated old-to-new code mapping, or a confirmed name-based rule that handles non-unique names. Also ask them to correct the catalog coverage note for 2024-02-05 to 2024-03-10.
5. **Decide how the 2024 gap is treated.** Options: exclude those days from the history window, or treat them as missing in the analysis. Record the decision before profiling.
6. **Once access and licence gates are passed, profile in this order:**
   a. Sales: check closed-day convention, negative or null units, and product counts before and after 2024-04-01, using a controlled sample.
   b. Weather: check full ranges for gaps and the earliest archive date, and confirm the reanalysis model.
   c. Holidays: probe 2025, check Easter Monday, and confirm regional days are absent.
   d. Calendar: check row count against expected days and confirm closed-day storage.
7. **Do not build a forecast until the must-need conditions are resolved.** Items 1 to 4 must be complete first.

## 7. Open questions for the human reviewer

1. Which city or municipality should be the shop location for the weather point? Discovery did not read `decisions.md` and found no city in any source read.
2. Does Legal approve production use of the Open-Meteo archive, given the register-versus-policy conflict and the unknown C3S upstream terms?
3. Does Legal approve production use of the Nager.Date holiday data, given the unknown licence and the MIT licence found only for the code repository?
4. Will Retail Operations approve analytics access to the sales table, and who will supply the old-to-new code crosswalk?
5. Should the 2024-02-05 to 2024-03-10 gap be excluded from the history window or treated as missing? Does the client agree?
6. Is the shop municipality known, so that local events in the calendar can be judged for relevance?
7. Are regional or local patron-saint days relevant to shop sales? If yes, who will supply them, since the national holiday source may omit them?

---

## Human review gate

Draft generated by the discovery agents for UC2 on 2026-11-28T13:14:58Z (model claude-haiku-5-5). It is a draft for review, not a decision.

Before any profiling or pipeline work, the reviewer confirms:

- [ ] Each verdict is supported by the evidence cited
- [ ] Every licence was read at its source, and the attribution text is recorded
- [ ] Access requests for the feasible-with-conditions sources are raised with the named owners
- [ ] Consent and purpose limits are understood, and the target population is filtered accordingly

**Blocker flags on sources not rejected (resolve or justify):**

- api.nager_public_holidays: LIC-UNKNOWN

**Open questions:**

1. Which city or municipality should be the shop location for the weather point? Discovery did not read decisions.md and found no city in any source read.
2. Does Legal approve production use of the Open-Meteo archive, given the register-versus-policy conflict and the unknown C3S upstream terms?
3. Does Legal approve production use of the Nager.Date holiday data, given the unknown licence and the MIT licence found only for the code repository?
4. Will Retail Operations approve analytics access to the sales table, and who will supply the old-to-new code crosswalk?
5. Should the 2024-02-05 to 2024-03-10 gap be excluded from the history window or treated as missing? Does the client agree?
6. Is the shop municipality known, so that local events in the calendar can be judged for relevance?
7. Are regional or local patron-saint days relevant to shop sales? If yes, who will supply them, since the national holiday source may omit them?

Reviewer: ____________________   Date: __________   Decision: proceed / proceed with conditions / stop
