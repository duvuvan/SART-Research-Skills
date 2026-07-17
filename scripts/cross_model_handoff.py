#!/usr/bin/env python3
"""Create, validate, and route blind SART cross-model checkpoint envelopes."""

from __future__ import annotations

import argparse
import hashlib
import json
import uuid
from pathlib import Path


SCHEMA = "sart-cross-model-handoff-v1"
CHECKPOINTS = {"research_design_freeze", "claim_integrity", "editorial_decision", "final_integrity"}


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(value: object) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def nested_keys(value: object) -> set[str]:
    if isinstance(value, dict):
        keys = set(value)
        for item in value.values():
            keys.update(nested_keys(item))
        return keys
    if isinstance(value, list):
        keys = set()
        for item in value:
            keys.update(nested_keys(item))
        return keys
    return set()


def create_envelope(checkpoint: str, owner: str, payload: dict, expected_fields: list[str], commitment_hash: str = "") -> dict:
    envelope = {
        "schema": SCHEMA,
        "handoff_id": str(uuid.uuid4()),
        "checkpoint": checkpoint,
        "owner": owner,
        "blind": True,
        "expected_result_fields": expected_fields,
        "primary_commitment_hash": commitment_hash,
        "payload": payload,
        "payload_sha256": digest(payload),
    }
    valid, findings = validate_envelope(envelope)
    envelope["valid"] = valid
    envelope["validation_findings"] = findings
    return envelope


def validate_envelope(envelope: dict) -> tuple[bool, list[str]]:
    findings = []
    if envelope.get("schema") != SCHEMA:
        findings.append("invalid_schema")
    if envelope.get("checkpoint") not in CHECKPOINTS:
        findings.append("invalid_checkpoint")
    if not envelope.get("handoff_id"):
        findings.append("missing_handoff_id")
    if not envelope.get("owner"):
        findings.append("missing_owner")
    if envelope.get("blind") is not True:
        findings.append("blind_flag_required")
    payload = envelope.get("payload")
    if not isinstance(payload, dict):
        findings.append("payload_must_be_object")
        payload = {}
    prohibited = {"owner_decision", "primary_decision", "editorial_decision", "primary_rationale"}
    leaked = sorted(prohibited & nested_keys(payload))
    if leaked:
        findings.append("primary_decision_leaked_into_blind_payload:" + ",".join(leaked))
    if envelope.get("payload_sha256") != digest(payload):
        findings.append("payload_hash_mismatch")
    fields = envelope.get("expected_result_fields")
    if not isinstance(fields, list) or not fields or not all(isinstance(value, str) and value for value in fields):
        findings.append("invalid_expected_result_fields")
    return not findings, findings


def validate_result(envelope: dict, result: dict) -> tuple[bool, list[str]]:
    findings = []
    if result.get("handoff_id") != envelope.get("handoff_id"):
        findings.append("handoff_id_mismatch")
    for field in envelope.get("expected_result_fields", []):
        if field not in result:
            findings.append(f"missing_result_field:{field}")
    return not findings, findings


def route(envelope: dict, primary: dict, independent: dict) -> dict:
    envelope_valid, envelope_findings = validate_envelope(envelope)
    unavailable = independent.get("status") in {"unavailable", "service_error"}
    if envelope_valid and unavailable:
        result_valid, result_findings = (independent.get("handoff_id") == envelope.get("handoff_id"), [])
        if not result_valid:
            result_findings = ["handoff_id_mismatch"]
    else:
        result_valid, result_findings = validate_result(envelope, independent) if envelope_valid else (False, [])
    if not envelope_valid:
        status = "malformed_envelope"
    elif not result_valid:
        status = "malformed_result"
    elif unavailable:
        status = "unavailable"
    elif independent.get("decision") == primary.get("decision"):
        status = "agreement"
    else:
        status = "divergence"
    return {
        "schema": "sart-cross-model-route-v1",
        "handoff_id": envelope.get("handoff_id"),
        "checkpoint": envelope.get("checkpoint"),
        "status": status,
        "primary_decision": primary.get("decision"),
        "independent_decision": independent.get("decision"),
        "envelope_findings": envelope_findings,
        "result_findings": result_findings,
        "requires_owner_reconsideration": status == "divergence",
        "requires_user_escalation": status in {"divergence", "malformed_envelope", "malformed_result"},
        "rule": "Agreement is not averaging; divergence returns to the accountable owner and user. The dispatcher never authors the final decision.",
    }


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create")
    create.add_argument("--checkpoint", choices=sorted(CHECKPOINTS), required=True)
    create.add_argument("--owner", required=True)
    create.add_argument("--payload", type=Path, required=True)
    create.add_argument("--expected-field", action="append", required=True)
    create.add_argument("--primary-commitment", type=Path)
    create.add_argument("--out", type=Path, required=True)
    validate = sub.add_parser("validate")
    validate.add_argument("--envelope", type=Path, required=True)
    validate.add_argument("--out", type=Path)
    route_parser = sub.add_parser("route")
    route_parser.add_argument("--envelope", type=Path, required=True)
    route_parser.add_argument("--primary", type=Path, required=True)
    route_parser.add_argument("--independent", type=Path, required=True)
    route_parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "create":
        commitment = digest(read_json(args.primary_commitment)) if args.primary_commitment else ""
        payload = create_envelope(args.checkpoint, args.owner, read_json(args.payload), args.expected_field, commitment)
        write_json(args.out, payload)
        return 0 if payload["valid"] else 2
    if args.command == "validate":
        envelope = read_json(args.envelope)
        valid, findings = validate_envelope(envelope)
        payload = {"schema": "sart-cross-model-envelope-validation-v1", "valid": valid, "findings": findings}
        if args.out:
            write_json(args.out, payload)
        print(json.dumps(payload, indent=2))
        return 0 if valid else 2
    payload = route(read_json(args.envelope), read_json(args.primary), read_json(args.independent))
    write_json(args.out, payload)
    print(json.dumps({"status": payload["status"]}))
    return 0 if payload["status"] == "agreement" else 1


if __name__ == "__main__":
    raise SystemExit(main())
