# Submission walkthrough

## Rule I wrote or accepted

I accepted the deterministic temporal-coverage and staleness rule in `discovery_agent/risk_rules.py`. It computes overlap against each candidate target window, reports `COV-PARTIAL-WINDOW` unless every target window has zero overlap, reports `COV-OUT-OF-WINDOW` for complete misses, and reports `FRS-STALE` only when a source end date is older than the configured threshold. In the UC1 EEA record, this gives `COV-PARTIAL-WINDOW` because 2005-2023 covers 24% of the prototype window and none of production.

## Sign-off claim traced to a record field

The traced conclusion in `outputs/UC1/signoff.json` starts from `internal.airq.station_readings` and uses `temporal.open_ended`. The matching record says that coverage is open-ended and has no end date, so the source is treated as still updating to the as-of date. It would change if the Environment Monitoring Unit confirms VR-03 was decommissioned on 2024-06-30, because then the record's temporal coverage would need station-specific end dates.

## Rejected source and why

I accepted the OpenAIRE Zenodo suggestion at the gate in `outputs/UC1/gate_decisions.json`. The agent's assessment in `outputs/UC1/records/link.openaire_result_ceaf34.json` was `not_feasible`: `explore.openaire.eu` was not in the allowlist, so inspection was refused with `ACC-UNREACHABLE`, and no licence or usable schema was read. The record also has no temporal start or end dates. The assessment's `INT-DUPLICATE-SOURCE` flag says UCI 360 supersedes it; that is the agent's assessment, not a source rejection I made at the gate.

## Memo conclusion

The UC1 memo concludes that the project is feasible with conditions rather than unconditionally feasible. It bases that on the must needs being met only through restricted or limited sources: N1 needs station access and VR-03 status confirmation, N2 needs a counter-to-station mapping and handling of the 2024 counting change, and N3 needs a resolved location and licence review. I agree because no must need is demonstrably unmet, but access, join and licence conditions are unresolved.
