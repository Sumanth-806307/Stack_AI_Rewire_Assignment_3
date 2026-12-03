"""Summarisers for self-describing metadata formats the supplementary URLs use.

The tool wrappers (fetch + call) are provided. The pure functions that do the
summarising are LEARNER TODOs (G3). The data-package summary is not graded in this version. They are pure so you can test them offline
against tests/fixtures/ without network or LLM.
"""
from __future__ import annotations

from .base import NotImplementedTool, ToolContext, tool

LARGE_RESOURCE_BYTES = 100_000_000


# ---------------------------------------------------------------------------
# Not graded in this version (former G2). Left as a stub: no graded link uses a data package.
# ---------------------------------------------------------------------------
# Spec: https://specs.frictionlessdata.io/data-package/
# Return a dict with EXACTLY these keys (tests/test_learner_gaps.py checks them):
#   title, version, profile          : str | None, copied from the package
#   declared_licences                : the package's "licenses" list, or None if absent/empty
#   temporal                         : {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"} from package["temporal"], or None
#   resources                        : [{"name", "path", "format", "bytes", "field_count"}] one per resource
#   total_bytes                      : sum of resource bytes (missing bytes count as 0)
#   largest_resource_bytes           : max resource bytes
#   matching_fields                  : fields whose name starts with any prefix in field_filter (all resources,
#                                      de-duplicated by name, max 60): [{"resource", "name", "unit", "source"}]
#                                      where "source" is field["source"]["name"] if present. [] if field_filter is None.
#   upstream_sources                 : sorted distinct field["source"]["name"] values across ALL fields
#   warnings                         : list containing (when they apply)
#                                        "NO_PACKAGE_LICENCE"         no package-level licence declared
#                                        "LARGE_RESOURCE"             any resource > LARGE_RESOURCE_BYTES
#                                        "MULTIPLE_UPSTREAM_SOURCES"  more than one upstream source
def datapackage_summary(package: dict, field_filter: list[str] | None = None) -> dict:
    raise NotImplementedTool("datapackage_summary is not implemented in this version (former G2).")


# ---------------------------------------------------------------------------
# LEARNER TODO (G3): JSON-stat 2.0 dataset -> summary
# ---------------------------------------------------------------------------
# Spec: https://json-stat.org/full/   (Eurostat's dissemination API returns this format)
# Return a dict with EXACTLY these keys:
#   label, updated, source           : copied from the dataset
#   dimensions                       : [{"id", "size", "labels"}] in the order of dataset["id"];
#                                      labels = first 10 "code: label" strings for that dimension
#   time                             : {"first", "last", "values"} for the "time" dimension (codes, sorted), or None
#   geo_codes                        : list of codes in the "geo" dimension, in index order ([] if no geo dimension)
#   expected_cells                   : product of dataset["size"]
#   value_count                      : number of non-null values (dataset["value"] can be a dict OR a list)
#   missing_cells                    : expected_cells - value_count
#   status_counts                    : {status_code: count} from dataset.get("status") (dict or list), {} if absent
#   warnings                         : list containing (when they apply)
#                                        "MISSING_CELLS"       missing_cells > 0
#                                        "NON_ISO_GEO_CODES"   any geo code that is not ISO 3166-1 alpha-2,
#                                                              including Eurostat's "UK" (ISO: GB) and "EL" (ISO: GR)
#                                                              and aggregates such as "EU27_2020"
# Hint: dimension categories look like
#   dataset["dimension"]["geo"]["category"] = {"index": {"UK": 0, "FR": 1}, "label": {"UK": "United Kingdom", ...}}
#   "index" can also be a list of codes.
def _category_codes(dim: dict) -> list[str]:
    """Codes of one dimension in index order. "index" is a dict {code: position} or a list of codes."""
    index = (dim.get("category") or {}).get("index") or []
    if isinstance(index, dict):
        return [code for code, _ in sorted(index.items(), key=lambda kv: kv[1])]
    return list(index)


def _non_null_count(values) -> int:
    """Count non-null entries of a JSON-stat "value" or "status" field, which is a dict (sparse) or a list."""
    items = values.values() if isinstance(values, dict) else (values or [])
    return sum(1 for v in items if v is not None)


# Eurostat uses UK (ISO GB) and EL (ISO GR); XK is not an ISO 3166-1 code. Aggregates such as EU27_2020 contain digits.
_NON_ISO_GEO = {"UK", "EL", "XK"}


def _is_iso_alpha2(code: str) -> bool:
    return len(code) == 2 and code.isalpha() and code.isupper() and code not in _NON_ISO_GEO


def jsonstat_summary(dataset: dict) -> dict:
    ids = list(dataset.get("id") or [])
    sizes = list(dataset.get("size") or [])
    dims = dataset.get("dimension") or {}

    dimensions, codes_by_id = [], {}
    for pos, dim_id in enumerate(ids):
        dim = dims.get(dim_id) or {}
        codes = _category_codes(dim)
        codes_by_id[dim_id] = codes
        labels = (dim.get("category") or {}).get("label") or {}
        dimensions.append({
            "id": dim_id,
            "size": sizes[pos] if pos < len(sizes) else len(codes),
            "labels": [f"{c}: {labels[c]}" if labels.get(c) else c for c in codes[:10]],
        })

    time_codes = sorted(codes_by_id.get("time", []))
    time = {"first": time_codes[0], "last": time_codes[-1], "values": time_codes} if time_codes else None
    geo_codes = codes_by_id.get("geo", [])

    expected = 1
    for s in sizes:
        expected *= s
    value_count = _non_null_count(dataset.get("value"))
    missing = expected - value_count

    status_counts: dict[str, int] = {}
    status = dataset.get("status")
    status_items = status.values() if isinstance(status, dict) else (status or [])
    for s in status_items:
        if s is not None:
            status_counts[s] = status_counts.get(s, 0) + 1

    warnings = []
    if missing > 0:
        warnings.append("MISSING_CELLS")
    if any(not _is_iso_alpha2(c) for c in geo_codes):
        warnings.append("NON_ISO_GEO_CODES")

    return {
        "label": dataset.get("label"),
        "updated": dataset.get("updated"),
        "source": dataset.get("source"),
        "dimensions": dimensions,
        "time": time,
        "geo_codes": geo_codes,
        "expected_cells": expected,
        "value_count": value_count,
        "missing_cells": missing,
        "status_counts": status_counts,
        "warnings": warnings,
    }


# ---------------------------------------------------------------------------
# Tool wrappers (provided)
# ---------------------------------------------------------------------------
@tool("summarize_datapackage",
      "Summarise a Frictionless Data Package descriptor (datapackage.json): licence declarations, temporal coverage, "
      "resource sizes, matching fields and their upstream sources. Reads only the descriptor, never the data files.",
      {"url": {"type": "string"},
       "field_filter": {"type": "array", "items": {"type": "string"},
                        "description": "Field-name prefixes to list, e.g. ['AB_', 'CD_load']"}},
      ["url"])
def summarize_datapackage(ctx: ToolContext, args: dict) -> dict:
    package, res = ctx.http.get_json(args["url"], max_bytes=5_000_000, agent=ctx.agent)
    return {"url": args["url"], "last_modified_header": res.headers.get("last-modified"),
            **datapackage_summary(package, args.get("field_filter"))}


@tool("summarize_jsonstat",
      "Summarise a JSON-stat 2.0 dataset (for example from the Eurostat dissemination API): dimensions, time coverage, "
      "geo codes, missing cells and status flags.",
      {"url": {"type": "string"}}, ["url"])
def summarize_jsonstat(ctx: ToolContext, args: dict) -> dict:
    dataset, _ = ctx.http.get_json(args["url"], max_bytes=5_000_000, agent=ctx.agent)
    return {"url": args["url"], **jsonstat_summary(dataset)}
