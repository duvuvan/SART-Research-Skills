#!/usr/bin/env python3
"""Enrich SART Paper nodes with OpenAlex and Semantic Scholar metadata."""

from __future__ import annotations

import argparse
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from graph_utils import add_edge, add_node, graph_indexes, load_graph, paper_id, write_graph


OPENALEX_SELECT = (
    "id,doi,display_name,publication_year,publication_date,type,cited_by_count,"
    "referenced_works,related_works,authorships,primary_location,open_access,concepts"
)
S2_FIELDS = (
    "paperId,corpusId,externalIds,url,title,abstract,venue,year,publicationDate,"
    "citationCount,referenceCount,influentialCitationCount,authors,references,citations"
)


def normalize_doi(value: str) -> str:
    value = (value or "").strip()
    value = value.removeprefix("https://doi.org/").removeprefix("http://doi.org/")
    value = value.removeprefix("doi:")
    return value.strip()


def request_json(url: str, headers: dict[str, str] | None = None, sleep_seconds: float = 0.0) -> dict | None:
    if sleep_seconds:
        time.sleep(sleep_seconds)
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            if response.status == 204:
                return None
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code in {404, 429}:
            return None
        raise


def first_author_names_openalex(work: dict) -> list[str]:
    names = []
    for authorship in work.get("authorships", []):
        author = authorship.get("author", {})
        if author.get("display_name"):
            names.append(author["display_name"])
    return names


def openalex_work_url(node: dict, mailto: str = "") -> str | None:
    data = node.get("data", {})
    doi = normalize_doi(str(data.get("doi", "")))
    params = {"select": OPENALEX_SELECT}
    if mailto:
        params["mailto"] = mailto
    query = urllib.parse.urlencode(params)
    if doi:
        return f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi)}?{query}"
    title = data.get("title") or node.get("label", "")
    if title:
        search_query = urllib.parse.urlencode({"search": title, "per_page": "1", **params})
        return f"https://api.openalex.org/works?{search_query}"
    return None


def parse_openalex_response(payload: dict | None) -> dict | None:
    if not payload:
        return None
    if "results" in payload:
        results = payload.get("results") or []
        return results[0] if results else None
    return payload


def enrich_openalex_node(nodes: dict[str, dict], edges: dict[str, dict], node: dict, args) -> dict:
    url = openalex_work_url(node, args.openalex_mailto)
    if not url:
        return {"status": "skipped", "reason": "missing DOI/title"}
    work = parse_openalex_response(request_json(url, sleep_seconds=args.sleep))
    if not work:
        return {"status": "not_found", "provider": "openalex"}

    data = {
        "openalex_id": work.get("id", ""),
        "openalex_url": work.get("id", ""),
        "doi": normalize_doi(work.get("doi", "")) or node.get("data", {}).get("doi", ""),
        "title": work.get("display_name", ""),
        "year": work.get("publication_year", ""),
        "publication_date": work.get("publication_date", ""),
        "entry_type": work.get("type", ""),
        "authors": first_author_names_openalex(work),
        "cited_by_count_openalex": work.get("cited_by_count", ""),
        "open_access": work.get("open_access", {}),
        "primary_location": work.get("primary_location", {}),
        "concepts": [
            {"id": concept.get("id", ""), "display_name": concept.get("display_name", ""), "score": concept.get("score", "")}
            for concept in work.get("concepts", [])[: args.max_concepts]
        ],
        "enriched_openalex": True,
    }
    add_node(nodes, node["id"], "Paper", data["title"] or node.get("label", node["id"]), data)

    if args.include_references:
        for ref_id in work.get("referenced_works", [])[: args.max_related]:
            ref_node_id = paper_id(title=ref_id)
            add_node(nodes, ref_node_id, "Paper", ref_id, {"openalex_id": ref_id, "enrichment_stub": True})
            add_edge(edges, node["id"], ref_node_id, "cites", {"provider": "openalex", "source": "referenced_works"})

    if args.include_related:
        for related_id in work.get("related_works", [])[: args.max_related]:
            related_node_id = paper_id(title=related_id)
            add_node(nodes, related_node_id, "Paper", related_id, {"openalex_id": related_id, "enrichment_stub": True})
            add_edge(edges, node["id"], related_node_id, "related_to", {"provider": "openalex"})

    return {"status": "enriched", "provider": "openalex", "openalex_id": work.get("id", "")}


def semantic_url(node: dict) -> str | None:
    data = node.get("data", {})
    doi = normalize_doi(str(data.get("doi", "")))
    if doi:
        return f"https://api.semanticscholar.org/graph/v1/paper/DOI:{urllib.parse.quote(doi)}?fields={urllib.parse.quote(S2_FIELDS)}"
    s2_id = data.get("semantic_scholar_paper_id")
    if s2_id:
        return f"https://api.semanticscholar.org/graph/v1/paper/{urllib.parse.quote(str(s2_id))}?fields={urllib.parse.quote(S2_FIELDS)}"
    return None


def enrich_semantic_node(nodes: dict[str, dict], edges: dict[str, dict], node: dict, args) -> dict:
    url = semantic_url(node)
    if not url:
        return {"status": "skipped", "reason": "missing DOI/S2 paperId"}
    headers = {}
    api_key = args.semantic_scholar_api_key or os.environ.get("SEMANTIC_SCHOLAR_API_KEY", "")
    if api_key:
        headers["x-api-key"] = api_key
    paper = request_json(url, headers=headers, sleep_seconds=args.sleep)
    if not paper:
        return {"status": "not_found", "provider": "semanticscholar"}

    external = paper.get("externalIds", {}) or {}
    data = {
        "semantic_scholar_paper_id": paper.get("paperId", ""),
        "semantic_scholar_corpus_id": paper.get("corpusId", ""),
        "semantic_scholar_url": paper.get("url", ""),
        "doi": normalize_doi(external.get("DOI", "")) or node.get("data", {}).get("doi", ""),
        "title": paper.get("title", ""),
        "abstract": paper.get("abstract", "") or node.get("data", {}).get("abstract", ""),
        "journal": paper.get("venue", "") or node.get("data", {}).get("journal", ""),
        "year": paper.get("year", "") or node.get("data", {}).get("year", ""),
        "publication_date": paper.get("publicationDate", ""),
        "authors": [author.get("name", "") for author in paper.get("authors", []) if author.get("name")],
        "cited_by_count_semantic_scholar": paper.get("citationCount", ""),
        "reference_count_semantic_scholar": paper.get("referenceCount", ""),
        "influential_citation_count_semantic_scholar": paper.get("influentialCitationCount", ""),
        "external_ids_semantic_scholar": external,
        "enriched_semantic_scholar": True,
    }
    add_node(nodes, node["id"], "Paper", data["title"] or node.get("label", node["id"]), data)

    if args.include_references:
        for ref in (paper.get("references") or [])[: args.max_related]:
            title = ref.get("title") or ref.get("paperId") or "Untitled Semantic Scholar reference"
            ref_node_id = paper_id(title=f"S2:{ref.get('paperId', title)}")
            add_node(
                nodes,
                ref_node_id,
                "Paper",
                title,
                {"semantic_scholar_paper_id": ref.get("paperId", ""), "enrichment_stub": True},
            )
            add_edge(edges, node["id"], ref_node_id, "cites", {"provider": "semanticscholar"})

    if args.include_citations:
        for citation in (paper.get("citations") or [])[: args.max_related]:
            title = citation.get("title") or citation.get("paperId") or "Untitled Semantic Scholar citation"
            citation_node_id = paper_id(title=f"S2:{citation.get('paperId', title)}")
            add_node(
                nodes,
                citation_node_id,
                "Paper",
                title,
                {"semantic_scholar_paper_id": citation.get("paperId", ""), "enrichment_stub": True},
            )
            add_edge(edges, citation_node_id, node["id"], "cites", {"provider": "semanticscholar"})

    return {"status": "enriched", "provider": "semanticscholar", "paperId": paper.get("paperId", "")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", required=True, help="Input graph JSON")
    parser.add_argument("--out", required=True, help="Output enriched graph JSON")
    parser.add_argument("--provider", choices=["openalex", "semanticscholar", "both"], default="openalex")
    parser.add_argument("--openalex-mailto", default="", help="Optional mailto parameter for OpenAlex polite pool")
    parser.add_argument("--semantic-scholar-api-key", default="", help="Optional Semantic Scholar API key")
    parser.add_argument("--include-references", action="store_true", help="Add outgoing citation/reference edges")
    parser.add_argument("--include-citations", action="store_true", help="Add incoming Semantic Scholar citation edges")
    parser.add_argument("--include-related", action="store_true", help="Add OpenAlex related_works edges")
    parser.add_argument("--max-related", type=int, default=20, help="Maximum citation/reference/related stubs per paper")
    parser.add_argument("--max-concepts", type=int, default=8, help="Maximum OpenAlex concepts to store per paper")
    parser.add_argument("--sleep", type=float, default=0.15, help="Delay between API calls in seconds")
    parser.add_argument("--limit", type=int, default=0, help="Limit number of Paper nodes to enrich; 0 means all")
    parser.add_argument("--report", help="Optional enrichment report JSON")
    args = parser.parse_args()

    graph = load_graph(args.graph)
    nodes, edges = graph_indexes(graph)
    paper_nodes = [node for node in nodes.values() if node.get("type") == "Paper" and not node.get("data", {}).get("enrichment_stub")]
    if args.limit:
        paper_nodes = paper_nodes[: args.limit]

    report = []
    for node in paper_nodes:
        item = {"node_id": node["id"], "label": node.get("label", "")}
        if args.provider in {"openalex", "both"}:
            item["openalex"] = enrich_openalex_node(nodes, edges, node, args)
        if args.provider in {"semanticscholar", "both"}:
            item["semanticscholar"] = enrich_semantic_node(nodes, edges, nodes[node["id"]], args)
        report.append(item)

    write_graph(nodes, edges, args.out)
    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    enriched = sum(
        1
        for item in report
        if item.get("openalex", {}).get("status") == "enriched"
        or item.get("semanticscholar", {}).get("status") == "enriched"
    )
    print(f"Wrote {args.out}; checked={len(report)}; enriched={enriched}; nodes={len(nodes)}; edges={len(edges)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
