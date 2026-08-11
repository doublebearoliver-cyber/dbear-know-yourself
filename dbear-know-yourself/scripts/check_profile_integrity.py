#!/usr/bin/env python3
"""Check profile identifiers, references, evidence coverage, and plan integrity."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ACTIVE = {"supported", "contested", "user_confirmed"}
ID_KEYS = {
    "claims": "id",
    "evidence": "id",
    "strengths": "id",
    "weaknesses": "id",
    "blind_spots": "id",
    "contradictions": "id",
    "interventions": "id",
    "session_summaries": "session_id",
}


def index_collection(
    data: dict[str, Any],
    collection: str,
    key: str,
    issues: list[str],
) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for position, item in enumerate(data.get(collection, [])):
        item_id = item.get(key)
        if not item_id:
            issues.append(f"{collection}[{position}]: missing {key}")
            continue
        if item_id in result:
            issues.append(f"{collection}: duplicate {key} {item_id}")
            continue
        result[item_id] = item
    return result


def check_reference_list(
    owner: str,
    values: list[str],
    target: dict[str, dict[str, Any]],
    target_name: str,
    issues: list[str],
) -> None:
    for value in values:
        if value not in target:
            issues.append(f"{owner}: missing {target_name} reference {value}")


def check_reciprocal(
    owner_type: str,
    owner_id: str,
    evidence_ids: list[str],
    evidence: dict[str, dict[str, Any]],
    evidence_field: str,
    issues: list[str],
) -> None:
    for evidence_id in evidence_ids:
        item = evidence.get(evidence_id)
        if item is not None and owner_id not in item.get(evidence_field, []):
            issues.append(
                f"{owner_type} {owner_id}: evidence {evidence_id} lacks reciprocal "
                f"{evidence_field}"
            )


def check_target_reciprocal(
    evidence_id: str,
    target_ids: list[str],
    targets: dict[str, dict[str, Any]],
    target_type: str,
    target_field: str,
    issues: list[str],
) -> None:
    for target_id in target_ids:
        target = targets.get(target_id)
        if target is not None and evidence_id not in target.get(target_field, []):
            issues.append(
                f"evidence {evidence_id}: {target_type} {target_id} lacks reciprocal "
                f"{target_field}"
            )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("profile", type=Path)
    args = parser.parse_args()

    try:
        data = json.loads(args.profile.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}")
        return 2

    issues: list[str] = []
    indexes = {
        name: index_collection(data, name, key, issues)
        for name, key in ID_KEYS.items()
    }
    claims = indexes["claims"]
    evidence = indexes["evidence"]
    strengths = indexes["strengths"]
    weaknesses = indexes["weaknesses"]
    blind_spots = indexes["blind_spots"]
    interventions = indexes["interventions"]

    consent = data.get("consent", {})
    if consent.get("persistent_storage") and not consent.get("consented_at"):
        issues.append("consent: persistent storage is true but consented_at is empty")

    for claim_id, claim in claims.items():
        supporting = claim.get("supporting_evidence_ids", [])
        counter = claim.get("counter_evidence_ids", [])
        if claim.get("status") in ACTIVE and not supporting:
            issues.append(f"claim {claim_id}: active claim has no supporting evidence")
        check_reference_list(
            f"claim {claim_id}", supporting + counter, evidence, "evidence", issues
        )
        check_reciprocal(
            "claim", claim_id, supporting, evidence, "supports_claim_ids", issues
        )
        check_reciprocal(
            "claim", claim_id, counter, evidence, "challenges_claim_ids", issues
        )

    for strength_id, strength in strengths.items():
        supporting = strength.get("supporting_evidence_ids", [])
        counter = strength.get("counter_evidence_ids", [])
        if strength.get("proof_level") in {"proven", "probable"} and not supporting:
            issues.append(
                f"strength {strength_id}: {strength.get('proof_level')} strength "
                "has no supporting evidence"
            )
        check_reference_list(
            f"strength {strength_id}", supporting + counter, evidence, "evidence", issues
        )
        check_reciprocal(
            "strength",
            strength_id,
            supporting,
            evidence,
            "supports_strength_ids",
            issues,
        )
        check_reciprocal(
            "strength",
            strength_id,
            counter,
            evidence,
            "challenges_strength_ids",
            issues,
        )

    for blind_id, blind in blind_spots.items():
        weakness_id = blind.get("weakness_id")
        weakness = weaknesses.get(weakness_id)
        if weakness is None:
            issues.append(
                f"blind spot {blind_id}: missing weakness reference {weakness_id}"
            )
        elif (
            blind.get("status") not in {"rejected", "retired"}
            and weakness.get("blind_spot_status") not in {"confirmed", "candidate"}
        ):
            issues.append(
                f"blind spot {blind_id}: linked weakness is not marked as a blind spot"
            )
        supporting = blind.get("supporting_evidence_ids", [])
        counter = blind.get("counter_evidence_ids", [])
        if blind.get("status") in ACTIVE and not supporting:
            issues.append(f"blind spot {blind_id}: active item has no supporting evidence")
        if not blind.get("alternative_explanations"):
            issues.append(f"blind spot {blind_id}: no alternative explanation")
        check_reference_list(
            f"blind spot {blind_id}",
            supporting + counter,
            evidence,
            "evidence",
            issues,
        )
        check_reciprocal(
            "blind spot",
            blind_id,
            supporting,
            evidence,
            "supports_blind_spot_ids",
            issues,
        )
        check_reciprocal(
            "blind spot",
            blind_id,
            counter,
            evidence,
            "challenges_blind_spot_ids",
            issues,
        )

    for weakness_id, weakness in weaknesses.items():
        supporting = weakness.get("supporting_evidence_ids", [])
        counter = weakness.get("counter_evidence_ids", [])
        if weakness.get("status") in ACTIVE and not supporting:
            issues.append(f"weakness {weakness_id}: active item has no supporting evidence")
        if not weakness.get("alternative_explanations"):
            issues.append(f"weakness {weakness_id}: no alternative explanation")
        check_reference_list(
            f"weakness {weakness_id}",
            supporting + counter,
            evidence,
            "evidence",
            issues,
        )
        check_reciprocal(
            "weakness",
            weakness_id,
            supporting,
            evidence,
            "supports_weakness_ids",
            issues,
        )
        check_reciprocal(
            "weakness",
            weakness_id,
            counter,
            evidence,
            "challenges_weakness_ids",
            issues,
        )
    for evidence_id, item in evidence.items():
        mappings = [
            ("supports_claim_ids", claims, "claim", "supporting_evidence_ids"),
            ("challenges_claim_ids", claims, "claim", "counter_evidence_ids"),
            (
                "supports_strength_ids",
                strengths,
                "strength",
                "supporting_evidence_ids",
            ),
            (
                "challenges_strength_ids",
                strengths,
                "strength",
                "counter_evidence_ids",
            ),
            (
                "supports_weakness_ids",
                weaknesses,
                "weakness",
                "supporting_evidence_ids",
            ),
            (
                "challenges_weakness_ids",
                weaknesses,
                "weakness",
                "counter_evidence_ids",
            ),
            (
                "supports_blind_spot_ids",
                blind_spots,
                "blind spot",
                "supporting_evidence_ids",
            ),
            (
                "challenges_blind_spot_ids",
                blind_spots,
                "blind spot",
                "counter_evidence_ids",
            ),
        ]
        for field, target, target_name, target_field in mappings:
            check_reference_list(
                f"evidence {evidence_id}",
                item.get(field, []),
                target,
                target_name,
                issues,
            )
            check_target_reciprocal(
                evidence_id,
                item.get(field, []),
                target,
                target_name,
                target_field,
                issues,
            )

    for contradiction_id, contradiction in indexes["contradictions"].items():
        check_reference_list(
            f"contradiction {contradiction_id}",
            contradiction.get("related_claim_ids", []),
            claims,
            "claim",
            issues,
        )

    for intervention_id, intervention in interventions.items():
        weakness_id = intervention.get("weakness_id")
        blind_id = intervention.get("blind_spot_id")
        weakness = weaknesses.get(weakness_id) if weakness_id else None
        blind = blind_spots.get(blind_id) if blind_id else None
        if weakness_id and weakness is None:
            issues.append(
                f"intervention {intervention_id}: missing weakness reference {weakness_id}"
            )
        if blind_id and blind is None:
            issues.append(
                f"intervention {intervention_id}: missing blind spot reference {blind_id}"
            )
        if not weakness_id and not blind_id:
            issues.append(f"intervention {intervention_id}: has no target")
        if (
            weakness is not None
            and blind is not None
            and blind.get("weakness_id") != weakness_id
        ):
            issues.append(
                f"intervention {intervention_id}: weakness and blind spot targets do not match"
            )
        if weakness is not None:
            if (
                weakness.get("status") == "hypothesis"
                and intervention.get("strategy_type") != "validation_experiment"
            ):
                issues.append(
                    f"intervention {intervention_id}: hypothesis weakness must use "
                    "a validation experiment first"
                )
            if weakness.get("status") in {"rejected", "retired"}:
                issues.append(
                    f"intervention {intervention_id}: targets a rejected or retired weakness"
                )
        if blind is not None:
            if (
                blind.get("status") == "hypothesis"
                and intervention.get("strategy_type") != "validation_experiment"
            ):
                issues.append(
                    f"intervention {intervention_id}: hypothesis blind spot must use "
                    "a validation experiment first"
                )
            if blind.get("status") in {"rejected", "retired"}:
                issues.append(
                    f"intervention {intervention_id}: targets a rejected or retired blind spot"
                )
            if blind.get("user_position") == "rejected":
                issues.append(
                    f"intervention {intervention_id}: user rejected the target blind spot"
                )
        if intervention.get("status") == "active":
            if not intervention.get("review_date"):
                issues.append(
                    f"intervention {intervention_id}: active plan has no review_date"
                )
            if not intervention.get("leading_metrics"):
                issues.append(
                    f"intervention {intervention_id}: active plan has no leading metric"
                )
            if not intervention.get("outcome_metrics"):
                issues.append(
                    f"intervention {intervention_id}: active plan has no outcome metric"
                )
            if not intervention.get("stop_condition"):
                issues.append(
                    f"intervention {intervention_id}: active plan has no stop condition"
                )

    active_interventions = [
        item for item in interventions.values() if item.get("status") == "active"
    ]
    if len(active_interventions) > 3:
        issues.append("interventions: more than three active plans")

    sessions = indexes["session_summaries"]
    for session_id, session in sessions.items():
        checks = [
            ("new_evidence_ids", evidence, "evidence"),
            ("updated_claim_ids", claims, "claim"),
            ("updated_strength_ids", strengths, "strength"),
            ("updated_weakness_ids", weaknesses, "weakness"),
            ("updated_blind_spot_ids", blind_spots, "blind spot"),
            ("updated_intervention_ids", interventions, "intervention"),
        ]
        for field, target, target_name in checks:
            check_reference_list(
                f"session {session_id}",
                session.get(field, []),
                target,
                target_name,
                issues,
            )

    readiness = data.get("model_status", {}).get("diagnosis_readiness")
    if readiness == "ready" and not (
        evidence and (claims or strengths or weaknesses or blind_spots)
    ):
        issues.append("model_status: ready diagnosis has no usable modeled evidence")

    if issues:
        print("INTEGRITY ISSUES")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print("INTEGRITY OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
