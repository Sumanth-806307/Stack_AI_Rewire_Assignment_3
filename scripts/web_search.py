#!/usr/bin/env python3
"""Step 2b search helper: ask the gateway's search model, print the answer and its citation URLs.

Usage: python scripts/web_search.py "<query>"
Env: ANTHROPIC_BASE_URL, ANTHROPIC_AUTH_TOKEN (required), WEB_SEARCH_MODEL (optional).
Standard library only. Never prints the token or the request body.
"""
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_MODEL = "gemini-3.8-flash"
TIMEOUT_SECONDS = 60


def fail(message, code=1):
    print(message, file=sys.stderr)
    sys.exit(code)


def citation_urls(data):
    """Collect citation URLs: message annotations (url_citation) and any top-level citations list."""
    urls = []
    try:
        message = data["choices"][0]["message"]
    except (KeyError, IndexError, TypeError):
        message = {}
    for annotation in message.get("annotations") or []:
        if isinstance(annotation, dict) and annotation.get("type") == "url_citation":
            url = (annotation.get("url_citation") or {}).get("url")
            if url:
                urls.append(url)
    for item in data.get("citations") or []:
        url = item.get("url") if isinstance(item, dict) else item
        if isinstance(url, str) and url:
            urls.append(url)
    seen, unique = set(), []
    for url in urls:
        if url not in seen:
            seen.add(url)
            unique.append(url)
    return unique


def main(argv):
    if len(argv) != 2 or not argv[1].strip():
        fail('usage: python scripts/web_search.py "<query>"', code=2)
    query = argv[1]

    base = os.environ.get("ANTHROPIC_BASE_URL", "").strip()
    token = os.environ.get("ANTHROPIC_AUTH_TOKEN", "").strip()
    if not base:
        fail("missing environment variable: ANTHROPIC_BASE_URL")
    if not token:
        fail("missing environment variable: ANTHROPIC_AUTH_TOKEN")
    model = os.environ.get("WEB_SEARCH_MODEL", "").strip() or DEFAULT_MODEL

    url = base.rstrip("/") + "/v1/chat/completions"
    body = {
        "model": model,
        "messages": [{"role": "user", "content": query}],
        "web_search_options": {},
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as err:
        fail(f"search request failed: HTTP {err.code} {err.reason}")
    except urllib.error.URLError as err:
        fail(f"search request failed: {err.reason}")

    try:
        data = json.loads(raw)
        answer = data["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        fail("search response has no answer text in choices[0].message.content")

    urls = citation_urls(data)
    print("Answer:")
    print((answer or "").strip())
    print()
    print("Citations:")
    if not urls:
        fail("no citations returned; do not use these results as suggestions", code=3)
    for url in urls:
        print(f"- {url}")


if __name__ == "__main__":
    main(sys.argv)
