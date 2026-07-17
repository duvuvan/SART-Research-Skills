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


def normalize_title(value: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[^\W_]+", value.lower(), flags=re.UNICODE)
        if len(token) > 2 and token not in {"the", "and", "for", "with", "from", "that", "this"}
    }


def title_similarity(declared: str, resolved: str) -> float | None:
    left, right = normalize_title(declared), normalize_title(resolved)
    return round(len(left & right) / len(left | right), 4) if left and right else None


def publication_year(message: dict) -> int | None:
    date = message.get("published") or message.get("issued") or {}
    parts = date.get("date-parts") if isinstance(date, dict) else None
    if not isinstance(parts, list) or not parts or not isinstance(parts[0], list) or not parts[0]:
        return None
    return parts[0][0] if isinstance(parts[0][0], int) else None


def provider_metadata(provider: str, payload: dict | None) -> dict:
    if not payload:
        return {}
    if provider == "crossref":
        message = payload.get("message", {})
        title = message.get("title", [""])
        updates = [*message.get("update-to", []), *message.get("updated-by", [])]
        return {
            "resolved_title": title[0] if isinstance(title, list) and title else str(title),
            "resolved_doi": normalize_doi(str(message.get("DOI") or "")),
            "resolved_year": publication_year(message),
            "updates": updates,
            "is_retracted": any("retract" in str(row.get("type", "")).lower() or "retract" in str(row.get("label", "")).lower() for row in updates if isinstance(row, dict)),
        }
    if provider == "openalex":
        year = payload.get("publication_year")
        return {
            "resolved_title": payload.get("title", ""),
            "resolved_doi": normalize_doi(str(payload.get("doi") or "")),
            "resolved_year": year,
            "is_retracted": bool(payload.get("is_retracted")),
        }
    if provider == "semanticscholar":
        external = payload.get("externalIds", {}) or {}
        return {
            "resolved_title": payload.get("title", ""),
            "resolved_doi": normalize_doi(str(external.get("DOI") or "")),
            "resolved_year": payload.get("year"),
            "is_retracted": False,
        }
    return {}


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
    request = urllib.request.Request(url, headers={"User-Agent": "SART-Research-Graph-Workflow/2.9.0", **(headers or {})})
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
        return f"https://api.semanticscholar.org/graph/v1/paper/DOI:{urllib.parse.quote(doi)}?fields=title,year,externalIds", headers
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
        request = urllib.request.Request(target[0], headers={"User-Agent": "SART-Research-Graph-Workflow/2.9.0"})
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
        result = {"provider": provider, "status": status, "identifier": identifier, "http_status": code, **provider_metadata(provider, payload)}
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
        declared_title = str(data.get("title") or data.get("source_title") or node.get("label", ""))
        similarities = [title_similarity(declared_title, str(check.get("resolved_title", ""))) for check in applicable if check.get("status") == "verified" and check.get("resolved_title")]
        similarities = [value for value in similarities if value is not None]
        best_similarity = max(similarities) if similarities else None
        identity_status = "matched" if best_similarity is not None and best_similarity >= 0.75 else "metadata_mismatch" if best_similarity is not None else "not_evaluated"
        integrity_status = "retracted" if any(check.get("is_retracted") for check in applicable) else "updated" if any(check.get("updates") for check in applicable) else "no_registered_update_found"
        status = "verified" if any(c["status"] == "verified" for c in applicable) else "not_found" if applicable and all(c["status"] == "not_found" for c in applicable) else "unresolvable"
        if status == "verified" and identity_status == "metadata_mismatch":
            status = "metadata_mismatch"
        records.append({"node_id": node["id"], "doi": doi, "arxiv_id": arxiv_id, "declared_title": declared_title, "status": status, "identity_status": identity_status, "best_title_similarity": best_similarity, "integrity_status": integrity_status, "checks": checks})
    statuses = ("verified", "metadata_mismatch", "not_found", "unresolvable")
    payload = {"schema": "sart-citation-verification-v2", "records": records, "summary": {status: sum(r["status"] == status for r in records) for status in statuses} | {"retracted": sum(r.get("integrity_status") == "retracted" for r in records)}}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload["summary"]))
    strict_findings = payload["summary"]["not_found"] + payload["summary"]["metadata_mismatch"] + payload["summary"]["retracted"]
    return 1 if args.strict and strict_findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
