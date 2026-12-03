"""Licence and structured-metadata extraction from dataset landing pages."""
from __future__ import annotations

import json
import re


def jsonld_datasets(html: str) -> list[dict]:
    """Return every schema.org Dataset object embedded as JSON-LD in a page.

    Many portals (Kaggle, Zenodo, data.gov, Hugging Face, Dataverse, CKAN sites) embed one.
    It is the most reliable machine-readable description of a dataset when it exists.
    """
    found = []
    for m in re.finditer(r"""(?is)<script[^>]*type=["']application/ld\+json["'][^>]*>(.*?)</script>""", html):
        try:
            data = json.loads(m.group(1).strip())
        except json.JSONDecodeError:
            continue
        items = data if isinstance(data, list) else data.get("@graph", [data]) if isinstance(data, dict) else []
        for item in items:
            if isinstance(item, dict) and "Dataset" in str(item.get("@type", "")):
                found.append(item)
    return found


def summarise_jsonld_dataset(d: dict) -> dict:
    """Keep the fields that matter for discovery, clipped for the model."""
    def name_of(v):
        if isinstance(v, list):
            return [name_of(x) for x in v][:5]
        if isinstance(v, dict):
            return v.get("name") or v.get("url") or v.get("@id")
        return v

    def clip(v, n=600):
        v = re.sub(r"<[^>]+>", " ", str(v)) if v is not None else None
        return None if v is None else (" ".join(v.split())[:n])

    dist = d.get("distribution") or []
    dist = dist if isinstance(dist, list) else [dist]
    return {
        "name": d.get("name"), "description": clip(d.get("description")),
        "license": d.get("license"), "creator": name_of(d.get("creator")), "publisher": name_of(d.get("publisher")),
        "datePublished": d.get("datePublished"), "dateModified": d.get("dateModified"),
        "temporalCoverage": d.get("temporalCoverage"), "spatialCoverage": name_of(d.get("spatialCoverage")),
        "isAccessibleForFree": d.get("isAccessibleForFree"), "keywords": clip(d.get("keywords"), 300),
        "variableMeasured": name_of(d.get("variableMeasured")),
        "distribution": [{k: x.get(k) for k in ("contentUrl", "encodingFormat", "fileFormat", "contentSize", "requiresSubscription", "name")
                          if isinstance(x, dict) and x.get(k) is not None} for x in dist[:10]],
    }


# ---------------------------------------------------------------------------
# LEARNER TODO (G1): find the licence of ANY dataset from its landing page
# ---------------------------------------------------------------------------
# Without this, every dataset link ends up LIC-UNKNOWN (a blocker) and verdicts are wrong.
#
# Contract (tests/test_learner_gaps.py::test_g1_* checks it):
#   extract_licence(html: str, jsonld: list[dict] | None = None) -> dict with EXACTLY these keys
#     licence_name : normalised name, one of e.g. "CC BY 4.0", "CC BY-SA 4.0", "CC BY-NC 4.0", "CC BY-NC-SA 4.0",
#                    "CC BY-ND 4.0", "CC0 1.0", "ODbL 1.0", "OGL v3.0", "MIT", "Apache-2.0"; None if not found
#                    or if the page says the licence is unknown/unspecified
#     licence_url  : the licence URL you found, or None
#     snippet      : the text or JSON-LD value you read it from (<= 400 chars), or None
#     found_in     : "json-ld" | "link" | "text" | None
#
# Order of evidence: JSON-LD "license" (string URL, or {"name", "url"}) first; then links to
# creativecommons.org / opendatacommons.org / nationalarchives.gov.uk (OGL) / choosealicense.com;
# then sentences such as "licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) license".
# jsonld defaults to jsonld_datasets(html) when None. Never guess: return None values when unsure.
_CC_CODES = {"by", "by-sa", "by-nd", "by-nc", "by-nc-sa", "by-nc-nd"}
_CC_URL = re.compile(r"creativecommons\.org/licen[cs]es/([a-z\-]+)/(\d\.\d)", re.I)
_CC0_URL = re.compile(r"creativecommons\.org/publicdomain/zero/1\.0|choosealicense\.com/licenses/cc0-1\.0", re.I)
_ODC_URL = re.compile(r"opendatacommons\.org/licen[cs]es/odbl/", re.I)
_OGL_URL = re.compile(r"nationalarchives\.gov\.uk/doc/open-government-licen[cs]e/version/(\d)", re.I)
_CHOOSE_URL = re.compile(r"choosealicense\.com/licen[cs]es/(mit|apache-2\.0)/?", re.I)
_APACHE_URL = re.compile(r"apache\.org/licen[cs]es/LICENSE-2\.0", re.I)
_CC_NAME = re.compile(r"\bCC[ -]?(BY(?:-(?:NC|SA|ND))*)\s*(\d\.\d)\b", re.I)
_CC_WORDS = re.compile(
    r"Creative Commons\s+Attribution(-NonCommercial)?(-ShareAlike|-NoDerivatives)?\s+(\d\.\d)", re.I)
_OGL_TEXT = re.compile(r"Open Government Licen[cs]e\s+v?(\d)(?:\.\d)?", re.I)
_UNKNOWN_WORDS = re.compile(r"\b(unknown|unspecified|not specified)\b", re.I)
_LINK = re.compile(r"""<a\b[^>]*\bhref=["']([^"']+)["'][^>]*>(.*?)</a>""", re.I | re.S)


def _clip(text: str, n: int = 400) -> str:
    return " ".join(text.split())[:n]


def _name_from_url(url: str) -> str | None:
    """Licence name from a licence URL, or None. Only URLs we can name exactly; never a guess."""
    if _CC0_URL.search(url):
        return "CC0 1.0"
    if m := _CC_URL.search(url):
        codes = m.group(1).lower()
        return f"CC {codes.upper()} {m.group(2)}" if codes in _CC_CODES else None
    if _ODC_URL.search(url):
        return "ODbL 1.0"
    if m := _OGL_URL.search(url):
        return f"OGL v{m.group(1)}.0"
    if m := _CHOOSE_URL.search(url):
        return "MIT" if m.group(1).lower() == "mit" else "Apache-2.0"
    if _APACHE_URL.search(url):
        return "Apache-2.0"
    return None


def _name_from_text(text: str) -> str | None:
    """Licence name from a licence phrase: the CC abbreviation first, then the spelled-out CC wording."""
    if m := _CC_NAME.search(text):
        return f"CC {m.group(1).upper()} {m.group(2)}"
    if m := _CC_WORDS.search(text):
        codes = "BY" + ("-NC" if m.group(1) else "") + (
            "-" + {"-sharealike": "SA", "-noderivatives": "ND"}[m.group(2).lower()] if m.group(2) else "")
        return f"CC {codes} {m.group(3)}"
    if m := _OGL_TEXT.search(text):
        return f"OGL v{m.group(1)}.0"
    return None


def _from_jsonld(jsonld: list[dict]) -> dict | None:
    for dataset in jsonld:
        lic = dataset.get("license")
        if lic is None:
            continue
        if isinstance(lic, str):
            url, name = lic, None
        elif isinstance(lic, dict):
            url, name = lic.get("url") or "", lic.get("name") or ""
        else:
            continue
        snippet = _clip(json.dumps(lic, ensure_ascii=False))
        found = (_name_from_url(url) if url else None) or (_name_from_text(name) if name else None)
        if found:
            return {"licence_name": found, "licence_url": url or None, "snippet": snippet, "found_in": "json-ld"}
        if _UNKNOWN_WORDS.search(f"{name} {url}"):
            # The publisher says the licence is unknown: that is a decisive answer, not a reason to keep looking.
            return {"licence_name": None, "licence_url": None, "snippet": snippet, "found_in": "json-ld"}
    return None


def _from_links(html: str) -> dict | None:
    for href, anchor in _LINK.findall(html):
        name = _name_from_url(href)
        if name:
            label = _clip(re.sub(r"<[^>]+>", " ", anchor), 200)
            return {"licence_name": name, "licence_url": href, "snippet": _clip(f"{label} ({href})"), "found_in": "link"}
    return None


def _from_text(html: str) -> dict | None:
    body = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", html)
    text = " ".join(re.sub(r"<[^>]+>", " ", body).split())
    for pattern in (_CC_NAME, _CC_WORDS, _OGL_TEXT):
        m = pattern.search(text)
        if m:
            name = _name_from_text(m.group(0))
            if name:
                start = max(0, m.start() - 80)
                return {"licence_name": name, "licence_url": None, "snippet": _clip(text[start:m.end() + 80]),
                        "found_in": "text"}
    return None


def extract_licence(html: str, jsonld: list[dict] | None = None) -> dict:
    """Licence of a dataset landing page. Evidence order: JSON-LD, then licence links, then licence wording in text.

    Returns the four keys licence_name, licence_url, snippet, found_in. Unknown stays None.
    """
    if jsonld is None:
        jsonld = jsonld_datasets(html)
    found = _from_jsonld(jsonld) or _from_links(html) or _from_text(html)
    return found or {"licence_name": None, "licence_url": None, "snippet": None, "found_in": None}
