# Decisions log

## Source suggestions (Step 2b)
One row per suggestion you accepted, rejected or revised, with your reason. Use the page's own wording for the reason.

| Suggestion (publisher, URL) | Need, window | Decision | Reason |
|---|---|---|---|
| EEA datahub item 6628e569-49a6-412f-a6a9-cca8ecafee5e (EEA), `https://www.eea.europa.eu/en/datahub/datahubitem-view/6628e569-49a6-412f-a6a9-cca8ecafee5e` | N6, prototype + production | accept | This indicator provides information on the number of deaths in the EU-27 Member States attributable to long-term exposure to fine particulate matter (PM2.5) since the year 2005 |
| Eurostat sdg_11_52 table (Eurostat), `https://ec.europa.eu/eurostat/databrowser/view/sdg_11_52/default/table?lang=en` | N6, prototype + production | accept | Premature deaths due to exposure to fine particulate matter (PM2.5) |
| Zenodo 14793603 (via OpenAIRE search page), `https://explore.openaire.eu/search/result?pid=10.5281%2Fzenodo.14793603` | N1, prototype | accept | This dataset represents hourly averaged measurements of 5 metal oxide chemical sensors embedded in an air quality chemical multisensor device. The certified analyzer was located on the field in a significantly polluted area, at road level, within an Italian city |
| UCI 360 air quality (UCI), `https://archive.ics.uci.edu/dataset/360/air+quality` | N1, prototype | accept | Contains the responses of a gas multisensor device deployed on the field in an Italian city. Hourly responses averages are recorded along with gas concentrations references from a certified analyzer. |

Chicago distractor link (`https://catalog.data.gov/dataset/open-air-chicago-hour-aggregations`): accept, with reason "Sensors deployed throughout the City by Open Air Chicago measuring fine particulate matter 2.5 (PM2.5) and nitrogen dioxide (NO2)", transcribed word for word from the learner's instruction (2026-12-03). Need N1, prototype window: taken from the README section 4 example entry, not restated by the learner; confirm. Added to `outputs/UC1/links.json` and `outputs/UC1/gate_decisions.json`. Host `catalog.data.gov` added to the allowlist on the learner's instruction (G6 row above).

Learner-given reasons above are copied word for word from the learner's message. Need ids and windows follow the table in this log (N6 both windows for the two national sources; N1 prototype for the two air-quality sources); the learner did not restate them.

Gate decisions (`outputs/UC1/gate_decisions.json`): all four links `accept`. The reasons are transcribed word for word from the learner's message, not written by Claude. Learner's accept decision and reasons given in the chat, 2026-11-28.

Host check results (recorded as findings, not fixed by Claude; learner decides G6):
- `www.eea.europa.eu`: `DOMAIN_NOT_ALLOWLISTED`. Not added.
- `ec.europa.eu`: `DOMAIN_NOT_ALLOWLISTED`. Not added. Same host as the prescribed Eurostat link; waits for G6.
- `explore.openaire.eu`: `DOMAIN_NOT_ALLOWLISTED`. Not added. The URL is an OpenAIRE search page, not an exact record page; a zenodo.org record URL would need its own host check.
- `archive.ics.uci.edu`: `status 200`, resolves to `/dataset/360/air+quality`. Host allowed.

Claude observations (facts only, not decisions; the learner decides and gives the reason):
- Search run 1 (prototype air quality, Italy 2004–05): answer named UCI 360; citations included an OpenAIRE search page, the UCI old URL, Kaggle TPS July 2021 (unrelated competition data), an RPubs blog and an ACP journal PDF. Only the first two are dataset-related, and the UCI URL is the same dataset as the prescribed UCI 360 link.
- Search run 2 (national PM2.5 deaths, Italy): citations included Eurostat sdg_11_52 pages, the EEA datahub item, INE Spain metadata (Spain, not Italy), and a PMC paper. The WHO GHO page appeared in the answer text but not in the citations, so it is not suggested.
- Coverage for the EEA item and the Eurostat product page: **not stated** in the fetched HTML. The EEA page is JavaScript-rendered and the Eurostat table page returned no usable text. Its metadata field shows "Interval Yearly", which is the page's config, not a coverage statement. Needs checking on the page in a browser.
- Both EEA and Eurostat items are the same dataset family as the prescribed Eurostat link (`sdg_11_52`). Check for duplication before accepting either.
- Citation URLs from `scripts/web_search.py` are `vertexaisearch.cloud.google.com/grounding-api-redirect/...` redirects. Each was resolved to the publisher URL shown above (HEAD request, no data downloaded). The script does not resolve redirects yet.
- Step 2 (scout) has not run, so the unmet needs above come from the brief and internal catalog, not from `candidates.json`.

Inspected through the workflow (at least one accepted extra source):

## G1 and G3: one edge case in each function
- **G1, `extract_licence`** (`discovery_agent/tools/licence.py` `_from_jsonld`): the edge case is a JSON-LD `license` that says "Unknown" (or similar) and carries no recognisable licence URL. The code returns `licence_name: None`, `found_in: "json-ld"` at that point and stops; it does not fall through to licence links or page text. This changes the `licence` field from "found in a later source" to a decisive unknown, so a page that says "Unknown" in JSON-LD but links a CC licence elsewhere is recorded as unknown, not as the CC licence.
- **G3, `jsonstat_summary`** (`discovery_agent/tools/formats.py` `jsonstat_summary`): the edge case is a JSON-stat `value` or `status` field given as a sparse dict (keyed by cell index) instead of a list, with gaps. The code counts only non-null entries, so `value_count` excludes gaps and `missing_cells = expected_cells - value_count` is set, raising `MISSING_CELLS`. A geo code such as `EL` (Eurostat's Greece) or `UK` is not ISO 3166-1 alpha-2, so `NON_ISO_GEO_CODES` is raised. That is a warning for the reader, not a refusal: the code is valid in Eurostat, it just does not match ISO.

## G4–G5: feasible for one need or window, not another
- Source and the rule or calibration decision: `link.uci_360` (UCI 360 air quality), calibration rule 2 (`LIC-NONCOMMERCIAL` alone blocks production use; prototype-only use is `feasible_with_conditions` with the condition "prototype use only"). Draft from `outputs/UC1/risk_assessment.json`; learner to confirm.
- Feasible for (need, window), and why: N1, prototype window. The source covers the Italian prototype window and is the only prototype-window source for hourly reference pollutant data, so N1 is `met_with_conditions` with the UCI link and the internal station readings. The condition is prototype use only.
- Not feasible for (need, window), and why: N1 production window and any production use. `LIC-NONCOMMERCIAL` is the blocker for production; the source has no production window in the candidate's `target_windows`.
- Reason for each red flag you dismissed: none dismissed. `DQ-SENTINEL-VALUES` and `DQ-METADATA-CONTRADICTION` (rule 10) are kept as conditions: declare `-200` as missing before use. `FRS-STALE` is kept as a condition for the production window, not for the prototype window (rule 5).

## G6: Allowlist changes
Exact hosts only. For each host: what it provides and why a broader domain is not needed.

| Host added | Needed for (source, page) | Why nothing broader | Date |
|---|---|---|---|
| `ec.europa.eu` | Eurostat `sdg_11_52` (N6), prescribed link and the accepted Eurostat table link | pending learner | 2026-11-28 (added on learner's instruction; justification pending learner) |
| `www.eea.europa.eu` | EEA datahub item 6628e569-… (N6), accepted link | pending learner | 2026-11-28 (approved by learner under G6; justification pending learner) |
| `catalog.data.gov` | Chicago distractor link `https://catalog.data.gov/dataset/open-air-chicago-hour-aggregations` (N1 candidate; not accepted at the gate) | Learner's justification, verbatim: "Sensors deployed throughout the City by Open Air Chicago measuring fine particulate matter 2.5 (PM2.5) and nitrogen dioxide (NO2)" | 2026-12-03 (added on learner's instruction) |

Hosts you chose **not** to add, and why:

## G5: Verdict calibration
- What changed: `discovery_agent/prompts/risk_assessor.md` replaced its TODO with a `## Verdict calibration` section of 10 numbered rules. Each rule ties a flag (with its severity from `config/red_flags.json`) and the need priority (must / should / could) to one verdict. Reasons:
  1. A blocker on a must need cannot be `feasible`. A named resolver makes it `feasible_with_conditions`; nobody able to resolve it makes it `not_feasible`. Reason: a must need with an unowned blocker is not deliverable.
  2. `LIC-NONCOMMERCIAL` blocks production only. Prototype-only use is `feasible_with_conditions`. Reason: the licence restricts use, not the data.
  3. `COV-OUT-OF-WINDOW` on every target window is `not_feasible`; a new window needs a new candidate. Reason: coverage is per window; no carry-over.
  4. `COV-PARTIAL-WINDOW` alone is `feasible_with_conditions`, naming the uncovered part; `partially_met` if it is a must need.
  5. `FRS-STALE` alone never gives `not_feasible`; for a production window it is a condition (a refresh source). Reason: a dated public benchmark is still usable context.
  6. One major flag gives at most `feasible_with_conditions`; two or more on a must need give `not_feasible` unless each has a named resolving condition.
  7. Minor flags alone keep `feasible`, listed as conditions.
  8. A source serving only should or could needs cannot make the overall verdict `not_feasible`.
  9. `INT-DUPLICATE-SOURCE` is `not_feasible` only if the superseding candidate is itself feasible for the same needs.
  10. `DQ-SENTINEL-VALUES` and `DQ-METADATA-CONTRADICTION` never give `feasible`; without a documented sentinel coding the affected needs are `not_feasible`.
- Verdict check against the rules, UC1 (`outputs/UC1/risk_assessment.json`, current run): all 10 sources checked. The must-need sources with majors (`internal.airq.station_readings`, `internal.traffic.hourly_counts`) have a named resolver for each major (rule 6). The sentinel sources (`internal.airq`, `internal.clinic`, `link.uci_360`) declare their coding as a condition (rule 10). Should/could-only sources (`api.nager_public_holidays`, `internal.clinic.resp_visits_daily`, `link.europa_6628e569_...`) are not `not_feasible` (rule 8). Duplicates (`link.europa_table_2a0029`, `link.openaire_result_ceaf34`) are `not_feasible` with a superseding feasible source (rule 9).
- Verdicts that changed (source: before → after, why). Compared `outputs/UC1_backup_20261203_092340/risk_assessment.json` (state before the marker-fix profile rerun) with the current run:
  - `link.europa_6628e569_49a6_412f_a6a9_c_2069b8` (EEA): `not_feasible` → `feasible_with_conditions`. Why: the profile stage output changed on the rerun; the calibration rules did not change in that window. Rule 4 covers the COV-PARTIAL-WINDOW; LIC-UNKNOWN is a blocker on a could need, so rule 8 keeps it from `not_feasible`.
  - `link.europa_table_2a0029` (Eurostat table): `feasible_with_conditions` → `not_feasible`. Why: profile output changed; rule 9 now applies (duplicate of EEA, which is feasible for N6).
  - `link.data_open_air_chicago_hour_aggre_d4970b` (Chicago): absent → `not_feasible`. Why: link added to the run; COV-GEO-MISMATCH and LIC-UNKNOWN with ACC-UNREACHABLE.
  - Note: the reruns were `--from-stage profile`, not `--from-stage assess`. The EEA and Eurostat changes are from profile-stage output variance, not from a rule edit; I did not isolate the cause further.

## G7: One agent failure, fixed at its cause
- **Symptom** (what was wrong in the output): the Scout's first `submit_candidates` call sent `unmet_needs` as one JSON-encoded string instead of an array of strings. The schema rejected it and the Scout had to retry.
- **Evidence** (trace event or transcript excerpt, with file and line or turn): `outputs/UC1/trace.jsonl`, the first `kind: submit, agent: scout, ok: false` event: `unmet_needs: '["N1 prototype (2004-03-10 to 2005-04-04): ..."]'`. Second submit `ok: true`. Schema: `discovery_agent/schemas/candidates.schema.json` line 110 (`type: array`).
- **Root cause** (prompt, tool description, validator, rule, or missing tool): prompt. `discovery_agent/prompts/scout.md` described `unmet_needs` in prose and never gave its shape, so the model serialised it as a string.
- **Fix** (file and diff summary): `discovery_agent/prompts/scout.md`, `unmet_needs` bullet. Added: "It is a JSON array of plain strings, one string per unmet need, for example `[...]`. Do not put the array inside a string ... An empty list is `[]`." No schema or validator change.
- **Re-run** (command): `python -m discovery_agent run --use-case UC1 --stop-after scout --no-input`, run in a scratch copy at `/tmp/g7` (copy of the repo, without `.venv`, `.git`, `outputs`). The real `outputs/UC1` was not re-run, so downstream stages are still from the earlier run.
- **Before / after** (measured): before (original UC1 plan+scout run): scout submits 2, first failed (`unmet_needs` string), 4 scout turns; whole run 6 LLM calls, 71,017 in / 12,397 out tokens, 18 tool calls. After (one sample): scout submits 2, first failed on a different error (`candidates/0: Additional properties are not allowed ('found_via_extra' was unexpected)`), second ok; `unmet_needs` is now a list of 7 strings. Totals: 8 LLM calls, 99,598 in / 15,510 out tokens, 19 tool calls. The `unmet_needs` failure did not recur in this one sample; the `found_via_extra` failure is a different, unfixed schema error. One sample is not enough to show the fix is reliable.
- **Decision this failure could affect:** the unmet-needs list is what the human reads at the candidate gate to choose which dataset links to supply. A failed submit that forces a retry adds tokens; it does not change the list itself, because the retry's output is what is saved.
- **Related source or test checked:** `discovery_agent/agents.py` (scout submit validation, no `unmet_needs` shape check); `candidates.schema.json`; the `found_via_extra` error is the next candidate for a G7-style fix (not done here).

**Status after re-run (2026-11-28): fix not yet effective.**
- Prompt edits made to `scout.md`: `unmet_needs` shape (first fix), then the exact candidate key list (second fix). Scratch runs: sample 2 had `found_via_extra`, `suspected_issues_dummy`, `title_dummy`. Sample 3 had `_`, `found_via_extra`, `suspected_issue_placeholder`, `title_note`. Both recovered on retry.
- Real re-run (`--stop-after scout`, then `--from-stage profile`) with the edited prompts: the scout's first submit sent `unmet_needs` as a JSON string again (the original failure), then an extra key `suspected_issues_placeholder`. Both recovered on retry.
- Other agents show the same pattern in the same run: planner `priority`, profiler `unknowns_note`/`start_date_note`/`metadata_note`/`approx_size_bytes`, risk assessor `link.openaire_result_ceaf34_placeholder`, memo writer missing an EEA id. Extra keys and invented ids seem to be a shared problem, not only a scout one.
- Backup of the pre-re-run UC1 outputs: `outputs/UC1_pre_rerun_backup/`.
- Re-run verdicts: overall `feasible_with_conditions`. EEA item, Open-Meteo, UCI and the internal sources are `feasible_with_conditions`. Eurostat table and Zenodo are `not_feasible`. The EEA item now has `COV-PARTIAL-WINDOW`. The memo was regenerated; it needs a fresh read before sign-off.
- Next fix to try: a shared rule in `_shared_rules.md`, or a validator that reports the allowed keys on each error. Not done here.

**Validator fix (2026-12-03): partly effective, not confirmed.**
- Change: `discovery_agent/agent.py` `validate()` now appends a hint to each schema error: for `additionalProperties`, the allowed keys of that object; for a `type` error on an array or object, "Send a JSON array/object, not a string containing JSON." The schema itself already rejected extra keys and string-encoded arrays before this change; the change only makes the retry message say how to fix them.
- Tests: `pytest tests/ -q`: 52 passed.
- Check: a bad scout payload now reports `unmet_needs: '[...]' is not of type 'array'. Send a JSON array, not a string containing JSON.` and `Allowed keys here: [...]`.
- Before (trace `outputs/UC1/trace.jsonl`, earlier scout runs): 4 scout submits, 2 failed (one `unmet_needs` string, one extra key).
- After (3 scout-only runs, `--stop-after scout`, scratch outputs `/tmp/g7_after_1..3`): 5 scout submits, 2 failed. Run 1: `candidates/4/target_windows: [] should be non-empty` (different error, not the G7 error). Run 2: `found_via_extra` extra key, with the allowed-keys hint, then recovered. Run 3: no failure. No `unmet_needs` string failure in these three runs.
- Status: extra-key failures still occur; the hint does not stop them. The validator fix is not a root-cause fix for the model's extra keys. Learner to decide the next step (a shared rule in `_shared_rules.md`, or a schema/tool change).

## Other decisions
