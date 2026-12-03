# Memo review: UC2

Reviewer: Sumanth H
Date: 2026-11-28
Decision: proceed with conditions

Transcribed from the reviewer's own JSON, without edits.

## Checklist
- verdicts_supported_by_evidence: true
- licences_read_and_attributions_recorded: true
- access_requests_raised_with_owners: false
- consent_and_purpose_limits_understood: true

## Blocker justifications
- **api.nager_public_holidays, LIC-UNKNOWN:** Serves N4 ('should' priority) only and does not block must needs; retained conditionally pending Legal confirmation of data reuse licence, commercial-use permission, and attribution requirements.

## Conditions summary
1. Raise analytics access requests with Retail Operations (internal.sales.daily_by_product) and Store Operations (internal.store.calendar).
2. Obtain validated old-to-new product code crosswalk for the 2024-04-01 'L'-suffix replacement from Retail Operations, and treat the 2024-02-05 to 2024-03-10 till-migration gap as missing rather than zero.
3. Obtain Legal sign-off on Open-Meteo upstream Copernicus C3S terms and production approval, as well as Nager.Date data licence.
4. Set and record the shop municipality and coordinates in decisions.md to replace the Milan probe point, and reconcile store calendar row count (~1,500 vs. ~1,740 days) and closed-day conventions.
