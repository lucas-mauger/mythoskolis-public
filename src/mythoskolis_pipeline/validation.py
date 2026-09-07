"""Validation rules for the synthetic public reference dataset."""

from __future__ import annotations

from typing import Any, Iterable

from .transform import build_graph_payload, extract_slug_default, normalize_participant, transformation_counts


VALIDATION_RULES = (
    "root_and_sections_are_mappings_or_lists",
    "entity_ids_are_present",
    "entity_ids_are_unique",
    "entity_slugs_are_present",
    "narrative_group_ids_are_present_and_unique",
    "entity_and_group_namespaces_do_not_collide",
    "narrative_group_slugs_are_present",
    "alias_directions_are_exclusive",
    "alias_targets_exist",
    "aliases_are_reciprocal",
    "declarations_have_valid_cardinality",
    "participants_are_well_formed_and_resolvable",
    "alter_self_nodes_are_not_relation_participants",
    "group_members_are_known_entities",
    "relations_keep_source_provenance",
    "projection_preserves_relation_coverage",
)


def _text(value: Any) -> str:
    return str(value or "").strip()


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else ([] if value is None else [value])


def _raw_declarations(data: dict[str, Any]) -> Iterable[tuple[str, int, dict[str, Any], str]]:
    sections = (("nuclear_families", "parents"), ("consorts", "partners"), ("siblings", "members"))
    for section, participant_key in sections:
        for index, declaration in enumerate(data.get(section) or []):
            if isinstance(declaration, dict):
                yield section, index, declaration, participant_key


def _citation_stats(data: dict[str, Any]) -> tuple[int, int]:
    records: list[tuple[str, str, str]] = []
    for _, _, declaration, _ in _raw_declarations(data):
        for source in declaration.get("sources") or []:
            if isinstance(source, dict):
                records.append((_text(source.get("author")), _text(source.get("work")), _text(source.get("passage"))))
    return len(records), len(set(records))


def build_validation_report(data: Any) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        return {"errors": ["document root must be a mapping"], "warnings": [], "stats": {"validation_rule_count": len(VALIDATION_RULES)}}

    for section in ("entities", "narrative_groups", "nuclear_families", "consorts", "siblings"):
        if section in data and not isinstance(data[section], list):
            errors.append(f"{section} must be a list")

    raw_entities = data.get("entities") or []
    raw_groups = data.get("narrative_groups") or []
    for index, entity in enumerate(raw_entities if isinstance(raw_entities, list) else []):
        if not isinstance(entity, dict):
            errors.append(f"entities[{index}] must be a mapping")
    for index, group in enumerate(raw_groups if isinstance(raw_groups, list) else []):
        if not isinstance(group, dict):
            errors.append(f"narrative_groups[{index}] must be a mapping")
    for section in ("nuclear_families", "consorts", "siblings"):
        values = data.get(section) or []
        for index, declaration in enumerate(values if isinstance(values, list) else []):
            if not isinstance(declaration, dict):
                errors.append(f"{section}[{index}] must be a mapping")

    entities = [entity for entity in raw_entities if isinstance(entity, dict)] if isinstance(raw_entities, list) else []
    groups = [group for group in raw_groups if isinstance(group, dict)] if isinstance(raw_groups, list) else []
    entity_ids: list[str] = []
    group_ids: list[str] = []
    entity_by_id: dict[str, dict[str, Any]] = {}

    for index, entity in enumerate(entities):
        entity_id = _text(entity.get("id"))
        if not entity_id:
            errors.append(f"entities[{index}] has no id")
            continue
        if entity_id in entity_by_id:
            errors.append(f"duplicate entity id: {entity_id}")
        entity_ids.append(entity_id)
        entity_by_id[entity_id] = entity
        if not extract_slug_default(entity.get("slug")):
            errors.append(f"entity {entity_id} has no usable slug")
        if _text(entity.get("alter_self")) and _text(entity.get("alter_target")):
            errors.append(f"entity {entity_id} cannot define alter_self and alter_target together")

    for index, group in enumerate(groups):
        group_id = _text(group.get("id"))
        if not group_id:
            errors.append(f"narrative_groups[{index}] has no id")
            continue
        if group_id in group_ids:
            errors.append(f"duplicate narrative group id: {group_id}")
        if group_id in entity_ids:
            errors.append(f"node id is shared by entity and narrative group: {group_id}")
        group_ids.append(group_id)
        if not extract_slug_default(group.get("slug")):
            errors.append(f"narrative group {group_id} has no usable slug")

    entity_id_set, group_id_set = set(entity_ids), set(group_ids)
    alter_self_ids = {_text(entity.get("id")) for entity in entities if _text(entity.get("alter_self"))}
    for entity in entities:
        entity_id = _text(entity.get("id"))
        for own_field, inverse_field in (("alter_self", "alter_target"), ("alter_target", "alter_self")):
            target_id = _text(entity.get(own_field))
            if not target_id:
                continue
            if target_id not in entity_id_set:
                errors.append(f"entity {entity_id} points {own_field} to missing entity {target_id}")
            elif _text(entity_by_id[target_id].get(inverse_field)) != entity_id:
                errors.append(f"entity {entity_id} has {own_field}={target_id} without reciprocal {inverse_field}")

    def validate_participants(raw: Any, path: str, *, allow_one_of: bool = True) -> list[dict[str, Any]]:
        parsed: list[dict[str, Any]] = []
        for index, participant in enumerate(_as_list(raw)):
            try:
                normalized = normalize_participant(participant, f"{path}[{index}]")
            except ValueError as error:
                errors.append(str(error))
                continue
            parsed.append(normalized)
            candidates = normalized.get("options", []) if normalized["kind"] == "one_of" else [normalized]
            if normalized["kind"] == "one_of" and not allow_one_of:
                errors.append(f"{path}[{index}] does not support one_of")
            for candidate in candidates:
                candidate_id = candidate["id"]
                if candidate["kind"] == "entity":
                    if candidate_id not in entity_id_set:
                        errors.append(f"{path}[{index}] references missing entity {candidate_id}")
                    if candidate_id in alter_self_ids:
                        errors.append(f"{path}[{index}] uses alter_self node {candidate_id} in a relation")
                else:
                    if candidate_id not in group_id_set:
                        errors.append(f"{path}[{index}] references missing narrative group {candidate_id}")
                    for member_id in candidate.get("member_ids", []):
                        if member_id not in entity_id_set:
                            errors.append(f"{path}[{index}] group {candidate_id} contains missing entity {member_id}")
                        elif member_id in alter_self_ids:
                            errors.append(f"{path}[{index}] group {candidate_id} contains alter_self node {member_id}")
                if normalized["kind"] == "one_of" and candidate["kind"] != "entity":
                    errors.append(f"{path}[{index}] uses unsupported narrative group inside one_of")
        return parsed

    for section, index, declaration, participant_key in _raw_declarations(data):
        path = f"{section}[{index}]"
        participants = validate_participants(declaration.get(participant_key), f"{path}.{participant_key}")
        if section == "nuclear_families":
            children = validate_participants(declaration.get("children"), f"{path}.children", allow_one_of=False)
            if not participants or not children:
                errors.append(f"{path} needs at least one parent and one child")
        elif len(participants) < 2:
            errors.append(f"{path} needs at least two participants")
        if section == "siblings":
            validate_participants(declaration.get("from"), f"{path}.from", allow_one_of=False)
        sources = declaration.get("sources")
        usable = [source for source in sources or [] if isinstance(source, dict) and any(_text(source.get(field)) for field in ("author", "work", "passage"))]
        if not usable:
            errors.append(f"{path} has no usable source citation")

    source_records, unique_citations = _citation_stats(data)
    stats: dict[str, Any] = {
        "entity_count": len(entities),
        "narrative_group_count": len(groups),
        "validation_rule_count": len(VALIDATION_RULES),
        "source_record_count": source_records,
        "unique_citation_count": unique_citations,
    }
    try:
        counts = transformation_counts(data)
        stats.update(counts)
        if not errors:
            payload = build_graph_payload(data)
            if counts["declaration_count"] and not payload["extended_relations"]:
                errors.append("projection lost every declared relation")
    except (KeyError, TypeError, ValueError) as error:
        errors.append(f"projection failed: {error}")

    if source_records != unique_citations:
        warnings.append(f"{source_records - unique_citations} source citation(s) are reused across declarations")
    return {"errors": errors, "warnings": warnings, "stats": stats}
