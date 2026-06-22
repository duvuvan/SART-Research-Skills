#!/usr/bin/env python3
"""Verify bibliographic identifiers against public scholarly indexes with a cache."""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def normalize_doi(value: str) -> str:
    value = re.sub(r"^https?://(dx\.)?doi\.org/", "", value.strip(), flags=re.I)
    return value.lower().removeprefix("doi:").strip()


class Cache:
    def __init__(self, path: Path, ttl_days: int):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.ttl = ttl_days * 86400
        self.db.execute("CREATE TABLE IF NOT EXISTS checks (provider TEXT, identifier TEXT, checked REAL, payload TEXT, PRIMARY KEY(provider, identifier))")

    def get(self, provider: str, identifier: str) -> dict | None:
        row = self.db.execute("SELECT checked, payload FROM checks WHERE provider=? AND identifier=?", (provider, identifier)).fetchone()
        if not row or time.time() - row[0] > self.ttl:
            return None
        return json.loads(row[1])

    def put(self, provider: str, identifier: str, payload: dict) -> None:
        self.db.execute("INSERT OR REPLACE INTO checks VALUES (?, ?, ?, ?)", (provider, identifier, time.time(), json.dumps(payload)))
        self.db.commit()


def fetch_json(url: str, headers: dict[str, str] | None = None) -> tuple[int, dict | None]:
    request = urllib.request.Request(url, headers={"User-Agent": "SART-Research-Graph-Workflow/2.5", **(headers or {})})
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return 0, None


def provider_url(provider: str, doi: str, arxiv_id: str, api_key: str) -> tuple[str, dict[str, str]] | None:
    if provider == "crossref" and doi:
        return f"https://api.crossref.org/works/{urllib.parse.quote(doi)}", {}
    if provider == "openalex" and doi:
        return f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi)}", {}
    if provider == "semanticscholar" and doi:
        headers = {"x-api-key": api_key} if api_key else {}
        return f"https://api.semanticscholar.org/graph/v1/paper/DOI:{urllib.parse.quote(doi)}?fields=title,externalIds", headers
    if provider == "arxiv" and arxiv_id:
        return f"https://export.arxiv.org/api/query?id_list={urllib.parse.quote(arxiv_id)}", {}
    return None


def verify_one(provider: str, doi: str, arxiv_id: str, cache: Cache, api_key: str) -> dict:
    identifier = doi or arxiv_id
    cached = cache.get(provider, identifier)
    if cached:
        return {**cached, "cached": True}
    target = provider_url(provider, doi, arxiv_id, api_key)
    if not target:
        return {"provider": provider, "status": "not_applicable", "identifier": identifier}
    if provider == "arxiv":
        request = urllib.request.Request(target[0], headers={"User-Agent": "SART-Research-Graph-Workflow/2.5"})
        try:
            with urllib.request.urlopen(request, timeout=25) as response:
                body = response.read().decode("utf-8", errors="replace")
            status = "verified" if f"/abs/{arxiv_id}" in body else "not_found"
            result = {"provider": provider, "status": status, "identifier": identifier}
        except (urllib.error.URLError, TimeoutError):
            result = {"provider": provider, "status": "service_error", "identifier": identifier}
    else:
        code, payload = fetch_json(*target)
        status = "verified" if code == 200 and payload else "not_found" if code in {404, 410} else "service_error"
        result = {"provider": provider, "status": status, "identifier": identifier, "http_status": code}
    cache.put(provider, identifier, result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=Path.home() / ".cache" / "sart" / "citation_verification.sqlite")
    parser.add_argument("--ttl-days", type=int, default=90)
    parser.add_argument("--providers", default="crossref,openalex,semanticscholar,arxiv")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    graph = json.loads(args.graph.read_text(encoding="utf-8"))
    cache = Cache(args.cache, args.ttl_days)
    providers = [p.strip() for p in args.providers.split(",") if p.strip()]
    api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "")
    records = []
    for node in graph.get("nodes", []):
        if node.get("type") not in {"Paper", "Standard"}:
            continue
        data = node.get("data", {})
        doi = normalize_doi(str(data.get("doi", "")))
        arxiv_id = str(data.get("arxiv_id", "")).strip()
        if not doi and not arxiv_id:
            records.append({"node_id": node["id"], "status": "unresolvable", "reason": "no DOI or arXiv identifier", "checks": []})
            continue
        checks = [verify_one(provider, doi, arxiv_id, cache, api_key) for provider in providers]
        applicable = [c for c in checks if c["status"] != "not_applicable"]
        status = "verified" if any(c["status"] == "verified" for c in applicable) else "not_found" if applicable and all(c["status"] == "not_found" for c in applicable) else "unresolvable"
        records.append({"node_id": node["id"], "doi": doi, "arxiv_id": arxiv_id, "status": status, "checks": checks})
    payload = {"schema": "sart-citation-verification-v1", "records": records, "summary": dict((s, sum(r["status"] == s for r in records)) for s in ("verified", "not_found", "unresolvable"))}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload["summary"]))
    return 1 if args.strict and payload["summary"]["not_found"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
