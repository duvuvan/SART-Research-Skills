"""Shared helpers for SART research graph scripts."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


SCHEMA = "sart-research-graph-v1"


def slug(text: str, prefix: str) -> str:
    cleaned = re.sub(r"\s+", " ", text or "").strip()
    digest = hashlib.sha1(cleaned.encode("utf-8")).hexdigest()[:10]
    return f"{prefix}-{digest}"


def paper_id(citekey: str = "", doi: str = "", title: str = "") -> str:
    if citekey:
        return f"P-{re.sub(r'[^A-Za-z0-9_.-]+', '_', citekey).strip('_')}"
    if doi:
        return slug(doi.lower(), "P")
    return slug(title, "P")


def empty_graph() -> dict:
    return {"schema": SCHEMA, "nodes": [], "edges": []}


def load_graph(path: str | Path | None) -> dict:
    if not path:
        return empty_graph()
    graph_path = Path(path)
    if not graph_path.exists():
        return empty_graph()
    return json.loads(graph_path.read_text(encoding="utf-8"))


def graph_indexes(graph: dict) -> tuple[dict[str, dict], dict[str, dict]]:
    nodes = {node["id"]: node for node in graph.get("nodes", [])}
    edges = {edge["id"]: edge for edge in graph.get("edges", [])}
    return nodes, edges


def add_node(nodes: dict[str, dict], node_id: str, node_type: str, label: str, data: dict) -> None:
    if node_id not in nodes:
        nodes[node_id] = {"id": node_id, "type": node_type, "label": label[:220], "data": data}
        return
    existing = nodes[node_id]
    if label and (not existing.get("label") or len(label) > len(existing["label"])):
        existing["label"] = label[:220]
    existing.setdefault("data", {}).update({k: v for k, v in data.items() if v not in ("", None, [], {})})


def add_edge(edges: dict[str, dict], source: str, target: str, edge_type: str, data: dict | None = None) -> None:
    data = data or {}
    edge_id = slug(f"{source}|{edge_type}|{target}|{json.dumps(data, sort_keys=True)}", "R")
    edges[edge_id] = {"id": edge_id, "source": source, "target": target, "type": edge_type, "data": data}


def write_graph(nodes: dict[str, dict], edges: dict[str, dict], out: str | Path) -> None:
    graph = {"schema": SCHEMA, "nodes": list(nodes.values()), "edges": list(edges.values())}
    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
