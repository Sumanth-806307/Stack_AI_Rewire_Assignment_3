# UC1 Feasibility Memo: Air quality and traffic (Valdena Civic Health Office)

As of 2026-10-15. Draft for the analytics lead and data owners. Prepared from the discovery outputs only. No access has been requested or granted, and no data was pulled.

## 1. Executive summary

Overall verdict: **feasible with conditions.** No must need is unmet, but none of the three must needs (N1, N2, N3) is ready to use today. Each depends on an access grant, a legal decision, or a data fix.

Facts that drive the verdict:

1. **Prototype can start now, with limits.** The UCI air-quality dataset (link.uci_360) covers 2004-03-10 to 2005-04-04 and gives hourly reference pollutants and temperature/humidity for one road-level site. Its licence conflicts (CC BY 4.0 in metadata; "research purposes only" in the notes). It is usable for prototype work only, and only after Legal decides the conflict.
2. **Production N1 depends on the city's own station data.** internal.airq.station_readings covers 2023 onward and is refreshed hourly. It needs an Environment Monitoring Unit access grant. Its sentinel coding is undocumented. Station VR-03 reportedly stopped on 2024-06-30, but the catalog still says "active".
3. **Production N2 (traffic) is the hardest must need.** internal.traffic.hourly_counts is the only traffic source. It has no station join key, its counter-to-station mapping is undocumented, and the counter replacement on 2024-03-18 changed how counts are recorded. That break falls inside the production window. Access is also restricted.
4. **N3 weather is covered for both windows, but only as modelled data.** Open-Meteo (api.open_meteo_archive) covers both windows at probed points. Its licence terms are mixed across upstream sources, and Legal sign-off is required for production use. The client's city coordinates are not in any source.
5. **Clinic data and N5 are constrained by policy.** Daily district counts (N4, should) are the only permitted clinic source. The policy does not say whether a live warning model is within its purpose. Patient-level data (N5, could) is excluded by policy, so N5 is unmet.

## 2. Need coverage

| Need id | Need | Priority | Status | Best source(s) | Gap |
|---|---|---|---|---|---|
| N1 | Hourly air-pollutant concentrations (NO2, PM2.5) | must | met with conditions (production); prototype only via a restricted dataset | internal.airq.station_readings (production); link.uci_360 (prototype) | Station data needs access and sentinel declaration. Prototype relies on UCI, which is restricted to prototype use with a licence conflict, a -200 missing code, and a single site. Chicago and Zenodo candidates are not usable. |
| N2 | Hourly vehicle traffic near monitoring stations | must | met with conditions | internal.traffic.hourly_counts | Access needed. No counter-to-station mapping. 2024-03-18 counting change inside the window. Timezone and DST rule undocumented. |
| N3 | Hourly temperature and humidity | must | met with conditions | api.open_meteo_archive (both windows); link.uci_360 (prototype) | Open-Meteo is modelled, not station data. Client point is an unset assumption. Legal sign-off for production. Full date coverage not verified. |
| N4 | Daily respiratory clinic visits by district | should | met with conditions | internal.clinic.resp_visits_daily; api.nager_public_holidays (calendar covariate only) | Access unapproved. Respiratory definition and district codes undocumented. Purpose fit unconfirmed. Small-cell rule missing. Holiday licence unknown; national holidays only. |
| N5 | Patient-level clinic visit records | could | unmet | none | No permitted source. The clinic_data_policy excludes the patient-level table. |
| N6 | National yearly context: PM2.5 deaths | could | partially met | link.europa_6628e569 (EEA) | Covers 2005–2023. About 24% of the prototype window and none of production. Licence unknown. |

## 3. Source assessments

Ordered by verdict. No source is feasible without conditions. Sources are listed in the order of the needs they serve.

### 3.1 Feasible with conditions

**internal.airq.station_readings** (City station readings, hourly NO2 and PM2.5; owner Environment Monitoring Unit)
- What it is: hourly NO2 and PM2.5 (µg/m³) per city station, keyed by station and UTC hour. About 4.2 million rows, coverage from 2023-01-01, open-ended, refreshed hourly (last refreshed 2026-10-14). Source: catalog record summary.
- Verdict: feasible with conditions. This is the only production source for N1.
- Key flags: ACC-RESTRICTED (warehouse_sql, auth required, no request evidence). GOV-CATALOG-WIKI-CONFLICT: wiki says VR-03 stopped 2024-06-30, catalog says active. DQ-SENTINEL-VALUES: no documented missing-value coding; not sampled.
- Conditions: Environment Monitoring Unit grants access. Station status is confirmed and the catalog updated. Sentinel coding is declared before use. Missingness from VR-03 from 2024-07-01 is handled explicitly. Cannot serve the prototype window.

**api.open_meteo_archive** (Open-Meteo Historical Weather API, reanalysis)
- What it is: modelled hourly reanalysis, queried by coordinates. Requested variables include temperature and relative humidity. Probes covered 2004-03-10 to 2004-03-12 and 2025-12-30 to 2025-12-31 at about 45.45N, 9.17E. Source: catalog record summary; discovery probes.
- Verdict: feasible with conditions. Serves N3 in both windows.
- Key flags: LIC-MIXED (major): API data are CC BY 4.0, but upstream terms differ and the reanalysis model is not named. LIC-ATTRIBUTION (minor). FRS-METADATA-DATE-MISLEADING (minor): licence page date 2026-11-28 is after as_of.
- Conditions: Legal confirms upstream terms and signs off production use. The client point is recorded as an assumption; Lisbon defaults must not be used. Request humidity explicitly, use UTC, and verify full date coverage. Include attribution. Record that the data are modelled, not observed.

**internal.clinic.resp_visits_daily** (Respiratory visits, daily by district; owner Clinical Analytics)
- What it is: daily respiratory visit counts by district, no patient identifiers. About 40,000 rows from 2022-01-01, daily refresh (last refreshed 2026-10-14). Source: catalog record summary.
- Verdict: feasible with conditions. Serves N4 only, and does not meet the hourly grain.
- Key flags: ACC-RESTRICTED (major): no approval recorded. GOV-PURPOSE-LIMITATION (major): the clinic_data_policy (last edited 2025-02-01) allows only daily district counts, and does not say whether a live warning model is in scope. DQ-UNDOCUMENTED-SCHEMA (major): respiratory definition, district codes and boundary history undocumented. DQ-SENTINEL-VALUES (minor): no small-cell suppression rule.
- Conditions: Clinical Analytics approves access and documents definitions and codes. Data Protection Office confirms purpose and small-cell disclosure. Null and zero coding declared.

**internal.traffic.hourly_counts** (Road traffic counts, hourly; owner Mobility Office)
- What it is: vehicles per hour by counter, keyed by counter_id and local timestamp (ts_local). About 15 million rows, coverage from 2021-01-01, open-ended, hourly refresh. Not sampled. Source: catalog record summary.
- Verdict: feasible with conditions. The only traffic source for N2.
- Key flags: ACC-RESTRICTED (major): warehouse_sql, request to Mobility Office, no connection attempted. GOV-CATALOG-WIKI-CONFLICT (major): wiki says counters were replaced on 2024-03-18 and counts changed from per-direction to combined; "do not compare without adjusting". The catalog has no note. INT-NO-JOIN-KEY (major): no station key or distance, so "near the stations" is unverified. DQ-DST-ARTEFACTS (minor): ts_local has no documented UTC offset.
- Conditions: Mobility Office approves access, provides a counter-to-station mapping (or the claim is dropped and the limit recorded), documents and adjusts the 2024-03-18 break, and documents the timezone and DST rule. Outage behaviour of zeros is checked.

**api.nager_public_holidays** (Nager.Date public holidays API, Italy)
- What it is: REST API returning national public holidays by year and country code. Source: catalog record summary.
- Verdict: feasible with conditions. Calendar covariate for N4 only. It does not supply counts.
- Key flags: LIC-UNKNOWN (blocker, rule): no licence found for the served data. The register says open data; the policy says production needs Legal sign-off. COV-GEO-MISMATCH (major): national only, no local feasts. Coverage: 2025 probed, 2024 not probed. Register lists v3; README shows v4.
- Conditions: Legal establishes the licence and signs off production. 2024 coverage and API version are confirmed. Local holidays are documented as not covered.

**link.europa_6628e569_49a6_412f_a6a9_c_2069b8** (EEA Datahub, premature deaths from PM2.5, EU SDG 11.5.2)
- What it is: annual national and NUTS2/3 estimates, 2005–2023, latest release 5 Dec 2025. Owner EEA. Source: catalog record summary and dataset link.
- Verdict: feasible with conditions. Serves N6 only, and only partly.
- Key flags: LIC-UNKNOWN (blocker, rule): the only licence string is a Copernicus attribution for the page, not for this indicator. COV-PARTIAL-WINDOW (major, rule): about 24% of the prototype window, none of production. DQ-UNDOCUMENTED-SCHEMA (major): no file sampled. FRS-METADATA-DATE-MISLEADING (minor): page dates after as_of.
- Conditions: Legal establishes reuse terms. A downloadable file is read to confirm schema and code system (ISO2 vs NUTS). Use the 2005–2023 release only. Production N6 stays unmet.

**link.uci_360** (UCI Air Quality dataset 360; Italian city; 2004–2005)
- What it is: one CSV of 9,357 hourly records from a road-level multisensor array with a co-located reference analyser. Covers 2004-03-10 to 2005-04-04. Static archive. Has reference CO, NOx, NO2 and benzene, plus temperature and humidity. No traffic and no clinic data. Source: catalog record summary; dataset link.
- Verdict: feasible with conditions. Prototype use only, for N1 and N3.
- Key flags: LIC-NONCOMMERCIAL (blocker, judgement): metadata says CC BY 4.0, but the notes restrict use to research and exclude commercial purposes. DQ-METADATA-CONTRADICTION (major, rule): declared no missing values, but notes say -200 is the missing tag. DQ-SENTINEL-VALUES (major): NMHC(GT) is about 90% -200; C6H6(GT) has negatives. FRS-STALE (major, rule): data end 2005-04-04. INT-REPRESENTATIVENESS (major): one site, city not named. LIC-ATTRIBUTION (minor).
- Conditions: Legal resolves the licence conflict before any use beyond prototyping. Declare -200 as missing. Exclude NMHC(GT). Check C6H6 negatives. Use for this single site only; do not generalise. Resolve end-date conflict (2005-02 vs 2005-04-04) and row count (9,357 vs 9,358). Apply calibration before using PT08 columns. Cite De Vito et al. (2008).

### 3.2 Not feasible

**link.data_open_air_chicago_hour_aggre_d4970b** (Chicago Open Air hourly aggregations)
- What it is: hourly PM2.5 and NO2 from sensors in Chicago, US. Landing page on data.gov. Source: catalog record summary.
- Verdict: not feasible for N1 prototype.
- Key flags: COV-GEO-MISMATCH (major): US city, not Italy. ACC-UNREACHABLE (blocker, rule): data host returned DOMAIN_NOT_ALLOWLISTED. LIC-UNKNOWN (blocker, rule): licence null. FRS-METADATA-DATE-MISLEADING (minor): dates after as_of.
- Conditions: none. The geography cannot be fixed. Do not pursue the refused host.

**link.europa_table_2a0029** (Eurostat sdg_11_52, PM2.5 premature deaths; landing page)
- What it is: candidate link to a Eurostat table. The landing page has no metadata, dimensions or data links. Source: catalog record summary; dataset link.
- Verdict: not feasible. Content, period and geography are unverified.
- Key flags: LIC-UNKNOWN (blocker, rule): licence null; copyright page returned 404. DQ-UNDOCUMENTED-SCHEMA (major). INT-DUPLICATE-SOURCE (minor, judgement): likely the same indicator as the EEA item, which supersedes it. ACC-MANUAL (minor).
- Conditions: none. The EEA item covers N6 instead.

**link.openaire_result_ceaf34** (OpenAIRE record for Zenodo DOI 10.5281/zenodo.14793603)
- What it is: candidate description of hourly metal-oxide sensor data at a road-level site in an Italian city. Source: catalog record summary.
- Verdict: not feasible. Host refused, so nothing could be read.
- Key flags: ACC-UNREACHABLE (blocker, rule): DOMAIN_NOT_ALLOWLISTED; do not retry. LIC-UNKNOWN (blocker, rule). DQ-UNDOCUMENTED-SCHEMA (major). INT-DUPLICATE-SOURCE (minor, judgement): the description closely matches UCI 360; not verified.
- Conditions: none. Any route around the refusal is out of scope.

## 4. Red-flag register

| Source id | Code | Severity | Evidence (short) | Raised by |
|---|---|---|---|---|
| api.nager_public_holidays | LIC-UNKNOWN | blocker | No licence for served data; policy and register conflict | rule |
| api.nager_public_holidays | COV-GEO-MISMATCH | major | National only; 2024 not probed | judgement |
| api.open_meteo_archive | LIC-MIXED | major | Upstream licence terms differ; model not named | rule |
| api.open_meteo_archive | LIC-ATTRIBUTION | minor | Attribution text required | rule |
| api.open_meteo_archive | FRS-METADATA-DATE-MISLEADING | minor | Licence page date after as_of | judgement |
| internal.airq.station_readings | ACC-RESTRICTED | major | Access request not evidenced | rule |
| internal.airq.station_readings | GOV-CATALOG-WIKI-CONFLICT | major | VR-03 off 2024-06-30 per wiki; catalog active | judgement |
| internal.airq.station_readings | DQ-SENTINEL-VALUES | major | No documented missing-value coding | judgement |
| internal.clinic.resp_visits_daily | ACC-RESTRICTED | major | No approval recorded | rule |
| internal.clinic.resp_visits_daily | DQ-UNDOCUMENTED-SCHEMA | major | Definitions and district codes undocumented | judgement |
| internal.clinic.resp_visits_daily | GOV-PURPOSE-LIMITATION | major | Policy allows daily counts only; live-warning use unclear | judgement |
| internal.clinic.resp_visits_daily | DQ-SENTINEL-VALUES | minor | No small-cell rule | judgement |
| internal.traffic.hourly_counts | ACC-RESTRICTED | major | Request to Mobility Office; not attempted | rule |
| internal.traffic.hourly_counts | GOV-CATALOG-WIKI-CONFLICT | major | 2024-03-18 counter change not in catalog | judgement |
| internal.traffic.hourly_counts | INT-NO-JOIN-KEY | major | No station key or distance | judgement |
| internal.traffic.hourly_counts | DQ-DST-ARTEFACTS | minor | No UTC offset documented | judgement |
| link.data_open_air_chicago_hour_aggre_d4970b | ACC-UNREACHABLE | blocker | DOMAIN_NOT_ALLOWLISTED | rule |
| link.data_open_air_chicago_hour_aggre_d4970b | LIC-UNKNOWN | blocker | Licence null | rule |
| link.data_open_air_chicago_hour_aggre_d4970b | COV-GEO-MISMATCH | major | US city, not Italy | judgement |
| link.data_open_air_chicago_hour_aggre_d4970b | FRS-METADATA-DATE-MISLEADING | minor | Dates after as_of | judgement |
| link.europa_6628e569_49a6_412f_a6a9_c_2069b8 | LIC-UNKNOWN | blocker | Only a page-level Copernicus attribution | rule |
| link.europa_6628e569_49a6_412f_a6a9_c_2069b8 | COV-PARTIAL-WINDOW | major | About 24% of prototype; 0% of production | rule |
| link.europa_6628e569_49a6_412f_a6a9_c_2069b8 | DQ-UNDOCUMENTED-SCHEMA | major | No file sampled | judgement |
| link.europa_6628e569_49a6_412f_a6a9_c_2069b8 | FRS-METADATA-DATE-MISLEADING | minor | Page dates after as_of | judgement |
| link.europa_table_2a0029 | LIC-UNKNOWN | blocker | Licence null; copyright page 404 | rule |
| link.europa_table_2a0029 | DQ-UNDOCUMENTED-SCHEMA | major | No metadata or data links | judgement |
| link.europa_table_2a0029 | INT-DUPLICATE-SOURCE | minor | Likely duplicates EEA item | judgement |
| link.europa_table_2a0029 | ACC-MANUAL | minor | Manual export; no file | rule |
| link.openaire_result_ceaf34 | ACC-UNREACHABLE | blocker | DOMAIN_NOT_ALLOWLISTED | rule |
| link.openaire_result_ceaf34 | LIC-UNKNOWN | blocker | Host refused before licence read | rule |
| link.openaire_result_ceaf34 | DQ-UNDOCUMENTED-SCHEMA | major | Nothing readable | judgement |
| link.openaire_result_ceaf34 | INT-DUPLICATE-SOURCE | minor | Possibly the UCI data; unverified | judgement |
| link.uci_360 | LIC-NONCOMMERCIAL | blocker | CC BY 4.0 vs research-only notes | judgement |
| link.uci_360 | DQ-METADATA-CONTRADICTION | major | Declared no missing values; notes say -200 | rule |
| link.uci_360 | DQ-SENTINEL-VALUES | major | -200 in many columns; C6H6 negatives | judgement |
| link.uci_360 | FRS-STALE | major | Ends 2005-04-04 | rule |
| link.uci_360 | INT-REPRESENTATIVENESS | major | One site; city unnamed | judgement |
| link.uci_360 | LIC-ATTRIBUTION | minor | Citation required | rule |

Note: the blocker flags on link.uci_360, api.nager_public_holidays and link.europa_6628e569 sit on sources rated "feasible with conditions". Each source may not be used until its blocker is cleared.

## 5. Conditions and owners

| Condition | Source(s) | Who can resolve | Blocking which need |
|---|---|---|---|
| Access granted for warehouse data | internal.airq.station_readings | Environment Monitoring Unit | N1 (production) |
| Station status (VR-03 and others) confirmed; catalog updated | internal.airq.station_readings | Environment Monitoring Unit; project data steward | N1 (production) |
| Sentinel coding declared (for example -200 to null) | internal.airq.station_readings; link.uci_360; internal.clinic.resp_visits_daily | Project data team | N1, N4 |
| Access granted for traffic data | internal.traffic.hourly_counts | Mobility Office | N2 |
| Counter-to-station mapping and distances | internal.traffic.hourly_counts | Mobility Office | N2 |
| 2024-03-18 counter change documented and adjusted | internal.traffic.hourly_counts | Mobility Office | N2 |
| Timezone and DST rule for ts_local | internal.traffic.hourly_counts | Mobility Office | N2 |
| Access approved for clinic counts | internal.clinic.resp_visits_daily | Clinical Analytics | N4 |
| Respiratory definition and district codes documented | internal.clinic.resp_visits_daily | Clinical Analytics | N4 |
| Live warning use confirmed within policy; small-cell disclosure rule | internal.clinic.resp_visits_daily | Data Protection Office | N4 |
| Licence and production sign-off for weather data | api.open_meteo_archive | Legal | N3 (production) |
| Client location coordinates recorded as an assumption | api.open_meteo_archive | Project team | N3 |
| Licence conflict for UCI resolved for prototype use | link.uci_360 | Legal | N1 (prototype), N3 (prototype) |
| Single-site and staleness limits accepted in method | link.uci_360 | Project team; analytics lead | N1, N3 (prototype) |
| Holiday data licence and production sign-off | api.nager_public_holidays | Legal | N4 (calendar covariate) |
| 2024 holiday coverage and API version confirmed | api.nager_public_holidays | Project data team | N4 (calendar covariate) |
| EEA licence and reuse terms | link.europa_6628e569 | Legal | N6 |
| EEA file schema and code system read | link.europa_6628e569 | Project data team | N6 |

## 6. Recommended next steps

1. **Raise access requests now.** Send them to the Environment Monitoring Unit (station readings), the Mobility Office (traffic counts) and Clinical Analytics (clinic counts). No request is recorded as raised yet.
2. **Ask Legal for four decisions:** the UCI licence conflict (prototype use); Open-Meteo upstream terms and production sign-off; the holiday data licence; and the EEA reuse terms.
3. **Ask the Data Protection Office** whether a live warning use fits the clinic_data_policy purpose, and whether small district-day cells may be used.
4. **Record the client location** as an assumption in decisions.md, with a justification, before setting Open-Meteo coordinates. Do not use the Lisbon default.
5. **Ask the Mobility Office** for the counter-to-station mapping and the 2024-03-18 adjustment method. If the mapping is not available, record that N2 cannot claim "near the stations".
6. **Ask the Environment Monitoring Unit** to confirm VR-03 status and any later changes. Update the catalog to match the wiki.
7. **Go / no-go for the prototype:** the UCI file may be profiled once Legal clears prototype use. Profile first: the -200 coding across all columns, the row count, and the end-date conflict. Keep the prototype limited to this single site.
8. **Production profiling, after access is granted:** first check station coverage by station and month (VR-03 gap from 2024-07-01), the traffic series before and after 2024-03-18, and the timezone alignment of ts_local with UTC. Then check Open-Meteo date coverage and humidity fields for both windows.
9. **Clinic profiling only after approval:** first the definition and district code list, then the small-cell counts.

## 7. Open questions for the human reviewer

1. Which city in northern Italy is the client, and what coordinates will the team use? The location must be recorded in decisions.md. Discovery found no source naming the city, and no decisions.md entry exists in the inputs.
2. Has anyone raised the access requests to the Environment Monitoring Unit, the Mobility Office or Clinical Analytics? The inputs show none raised or granted.
3. Does Legal accept prototype use of UCI given the CC BY 4.0 metadata versus the research-only notes?
4. Is a live patient-warning model within the purpose of the clinic_data_policy? The policy does not say so.
5. Is the VR-03 switch-off of 2024-06-30 real? The wiki says so, and the catalog says otherwise.
6. Does the Mobility Office hold a counter-to-station mapping? If not, will the team drop the "near stations" claim?
7. Is national-only holiday coverage acceptable for district-level counts?
8. Is modelled reanalysis weather acceptable in place of station observations for the warning use?
9. Is the Eurostat table sdg_11_52 the same indicator as the EEA item? The discovery treated it as superseded, but this was not verified.
10. Which holiday API version is used in production: v3 (register) or v4 (README)?

---

## Human review gate

Draft generated by the discovery agents for UC1 on 2026-12-03T09:36:06Z (model claude-haiku-5-5). It is a draft for review, not a decision.

Before any profiling or pipeline work, the reviewer confirms:

- [ ] Each verdict is supported by the evidence cited
- [ ] Every licence was read at its source, and the attribution text is recorded
- [ ] Access requests for the feasible-with-conditions sources are raised with the named owners
- [ ] Consent and purpose limits are understood, and the target population is filtered accordingly

**Blocker flags on sources not rejected (resolve or justify):**

- api.nager_public_holidays: LIC-UNKNOWN
- link.europa_6628e569_49a6_412f_a6a9_c_2069b8: LIC-UNKNOWN
- link.uci_360: LIC-NONCOMMERCIAL

**Open questions:**

1. Which city in northern Italy is the client, and what coordinates will the team use for the Open-Meteo call? The location must be recorded as an assumption in decisions.md; no such entry is in the inputs.
2. Have access requests been raised with the Environment Monitoring Unit, the Mobility Office and Clinical Analytics? The inputs show none raised or granted.
3. Does Legal accept prototype use of the UCI air-quality dataset, given CC BY 4.0 metadata versus the research-only notes?
4. Is a live patient-warning model within the purpose of the clinic_data_policy? The policy does not say so.
5. Is the VR-03 switch-off on 2024-06-30 (per the wiki) correct, given the catalog still shows the station as active?
6. Does the Mobility Office hold a counter-to-station mapping with distances? If not, should the 'near the monitoring stations' claim be dropped?
7. Is national-only holiday coverage acceptable for district-level clinic counts?
8. Is modelled reanalysis weather acceptable in place of station observations for the warning use?
9. Is Eurostat table sdg_11_52 the same indicator as the EEA item? Discovery treated it as superseded, but could not verify this.
10. Which holiday API version is used in production: v3 (register) or v4 (GitHub README)?

Reviewer: ____________________   Date: __________   Decision: proceed / proceed with conditions / stop
