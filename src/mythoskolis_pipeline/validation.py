from __future__ import annotations

from collections import Counter
from typing import Any

from .transform import (
    RELATION_SECTIONS,
    build_graph_payload,
    clean_sources,
    dedupe_relations,
    expand_relation_declarations,
    extract_relation_alternative_ids,
    extract_relation_self_uncertain_ids,
    extract_relation_target_ids,
)


def _relation_entry_count(data: dict[str, Any]) -> int:
    count = 0
    for entity in data.get("entities", []):
        if not isinstance(entity, dict):
            continue
        relations = entity.get("relations") or {}
        for section in RELATION_SECTIONS:
            count += len(relations.get(section) or [])
    return count


def build_ego_graph(payload: dict[str, Any], entity_id: str) -> dict[str, list[dict[str, Any]]]:
    relations = payload.get("relations", [])
    parents = [
        relation
        for relation in relations
        if relation.get("type") == "parent" and relation.get("target_id") == entity_id
    ]
    children = [
        relation
        for relation in relations
        if relation.get("type") == "parent" and relation.get("source_id") == entity_id
    ]
    siblings = [
        relation
        for relation in relations
        if relation.get("type") == "sibling"
        and entity_id in {relation.get("source_id"), relation.get("target_id")}
    ]
    consorts = [
        relation
        for relation in relations
        if relation.get("type") == "consort"
        and entity_id in {relation.get("source_id"), relation.get("target_id")}
    ]
    return {
        "parents": parents,
        "children": children,
        "siblings": siblings,
        "consorts": consorts,
    }


def validate_graph_coverage(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    entities = payload.get("entities", [])
    relations = payload.get("relations", [])
    for entity in entities:
        entity_id = entity.get("id")
        if not entity_id:
            continue
        expected = {
            "parents": len(
                [
                    relation
                    for relation in relations
                    if relation.get("type") == "parent"
                    and relation.get("target_id") == entity_id
                ]
            ),
            "children": len(
                [
                    relation
                    for relation in relations
                    if relation.get("type") == "parent"
                    and relation.get("source_id") == entity_id
                ]
            ),
            "siblings": len(
                [
                    relation
                    for relation in relations
                    if relation.get("type") == "sibling"
                    and entity_id in {relation.get("source_id"), relation.get("target_id")}
                ]
            ),
            "consorts": len(
                [
                    relation
                    for relation in relations
                    if relation.get("type") == "consort"
                    and entity_id in {relation.get("source_id"), relation.get("target_id")}
                ]
            ),
        }
        actual = {
            key: len(values)
            for key, values in build_ego_graph(payload, entity_id).items()
        }
        for key, expected_count in expected.items():
            if actual[key] != expected_count:
                errors.append(
                    f"coverage mismatch for {entity_id}: {key} expected {expected_count}, got {actual[key]}"
                )
    return errors


def build_validation_report(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    entities = [entity for entity in data.get("entities", []) if isinstance(entity, dict)]
    raw_ids = [str(entity.get("id") or "").strip() for entity in entities]
    known_ids = {entity_id for entity_id in raw_ids if entity_id}

    if not isinstance(data.get("entities"), list):
        errors.append("root field 'entities' must be a list")
        return {"errors": errors, "warnings": warnings, "stats": {}}

    duplicate_ids = [entity_id for entity_id, count in Counter(raw_ids).items() if entity_id and count > 1]
    for entity_id in duplicate_ids:
        errors.append(f"duplicate entity id: {entity_id}")

    for entity in entities:
        entity_id = str(entity.get("id") or "").strip()
        if not entity_id:
            errors.append("entity missing id")
            continue
        relations = entity.get("relations") or {}
        if not isinstance(relations, dict):
            errors.append(f"entity {entity_id}: relations must be an object")
            continue

        for alias_field in ("alter_self", "alter_target", "alter"):
            alias_id = str(entity.get(alias_field) or "").strip()
            if alias_id and alias_id not in known_ids:
                errors.append(f"entity {entity_id}: {alias_field} points to missing entity {alias_id}")

        for section, entries in relations.items():
            if section not in RELATION_SECTIONS:
                errors.append(f"entity {entity_id}: unknown relation section '{section}'")
                continue
            if not isinstance(entries, list):
                errors.append(f"entity {entity_id}: relation section '{section}' must be a list")
                continue
            for index, entry in enumerate(entries):
                if not isinstance(entry, dict):
                    errors.append(f"entity {entity_id}: relation {section}[{index}] must be an object")
                    continue
                target_ids = extract_relation_target_ids(entry)
                alternative_ids = extract_relation_alternative_ids(entry)
                uncertain_self_ids = extract_relation_self_uncertain_ids(entry)
                if not (target_ids or alternative_ids or uncertain_self_ids):
                    errors.append(
                        f"entity {entity_id}: relation {section}[{index}] has no target ids or uncertainty candidates"
                    )
                for target_id in target_ids + alternative_ids + uncertain_self_ids:
                    if target_id not in known_ids:
                        errors.append(
                            f"entity {entity_id}: relation {section}[{index}] points to missing entity {target_id}"
                        )
                if not clean_sources(entry.get("sources")):
                    warnings.append(
                        f"entity {entity_id}: relation {section}[{index}] has no usable source citation"
                    )

    stats: dict[str, Any] = {
        "entity_count": len(entities),
        "relation_entry_count": _relation_entry_count(data),
    }

    if errors:
        return {"errors": errors, "warnings": warnings, "stats": stats}

    expanded_relations = expand_relation_declarations(data)
    payload = build_graph_payload(data)
    stats["expanded_relation_count"] = len(expanded_relations)
    stats["graph_relation_count"] = len(payload.get("relations", []))
    stats["deduped_relation_count"] = len(dedupe_relations(expanded_relations))
    errors.extend(validate_graph_coverage(payload))

    return {
        "errors": errors,
        "warnings": warnings,
        "stats": stats,
        "payload": payload,
    }
