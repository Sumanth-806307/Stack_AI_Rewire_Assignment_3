# Step 0 checks (UC1)

Date: 2026-11-28

## Environment
- venv: `.venv` created, `requirements.txt` installed (Python 3.13.13).
- Gateway variables: `ANTHROPIC_BASE_URL` set, `ANTHROPIC_AUTH_TOKEN` set, `ANTHROPIC_MODEL` set. Values not printed.
- Model id in use: `claude-haiku-5-5`

## Offline tests (`python -m pytest tests/ -q`)
- `tests/test_tools_offline.py`: 24 passed, 0 failed
- `tests/test_agent_loop.py`: 7 passed, 0 failed
- `tests/test_learner_gaps.py`: 1 passed, 20 failed (expected until learner implements G1, G3, G4, G5, G6)
  - G1 (licence extraction): 9 failed (`test_g1_*`)
  - G3 (Eurostat JSON-stat / list values): 2 failed (`test_g3_*`)
  - G4 (temporal coverage rule): 7 failed (`test_g4_*`, rule is a learner TODO)
  - G5 (risk assessor calibration): 1 failed (`test_g5_calibration_rules_written`)
  - G6 (allowlist for `ec.europa.eu`): 1 failed (`test_g6_supplementary_hosts_allowlisted[ec.europa.eu]`)
- Total across the three files: 32 passed, 20 failed (52 collected).

## Use case validation
- `python -m discovery_agent validate-use-case UC1`: `UC1: OK` (saved to `outputs/UC1/use_case_validation.txt`).

## Tool smoke tests (no LLM)
- `search_internal_catalog` ("hourly air quality NO2 PM2.5 monitoring station"): JSON returned; hits `airq.station_readings`, `traffic.hourly_counts`, wiki pages `station_network`, `counter_replacement_2024`.
- `inspect_dataset_link` (`https://archive.ics.uci.edu/dataset/360/air+quality`): JSON returned; `link_type` `uci_dataset_page`, `source_id` `link.uci_360`, host allowed.
- `list_external_register` (`{}`): JSON returned; includes `policy.open_data_links`, `api.open_meteo_archive`, and others.
