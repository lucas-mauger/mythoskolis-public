"""Reference projection of Mythoskolis' public factorized YAML contract.

Production runs in JavaScript inside the private Astro application. This
module is a compact semantic reference: it keeps the same top-level
declarations, expands them to an application read model and contains no
production UI code or private corpus.
"""

from __future__ import annotations

import copy
import unicodedata
from itertools import combinations
from typing import Any, Iterable


UNDIRECTED_RELATION_TYPES = {"sibling", "consort"}
PASSAGE_DASHES = "‐‑‒–—―−"


def _text(value: Any) -> str:
    return str(value or "").strip()


def _unique(values: Iterable[Any]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        normalized = _text(value)
        if normalized and normalized not in seen:
            seen.add(normalized)
            result.append(normalized)
    return result


def extract_slug_default(slug: Any) -> str:
    if isinstance(slug, str):
        return slug.strip()
    if isinstance(slug, list):
        for key in ("default", "fr", "en"):
            for item in slug:
                if isinstance(item, dict) and _text(item.get(key)):
                    return _text(item[key])
    if isinstance(slug, dict):
        return _text(slug.get("default") or slug.get("fr") or slug.get("en"))
    return ""


def extract_slug_en(slug: Any) -> str:
    if isinstance(slug, list):
        for item in slug:
            if isinstance(item, dict) and _text(item.get("en")):
                return _text(item["en"])
    if isinstance(slug, dict):
        return _text(slug.get("en"))
    return ""


def normalize_entity(entity: dict[str, Any]) -> dict[str, Any]:
    entity_id = _text(entity.get("id"))
    slug = extract_slug_default(entity.get("slug")) or entity_id
    slug_en = extract_slug_en(entity.get("slug"))
    raw_name = entity.get("name")
    if isinstance(raw_name, dict):
        name_fr = _text(raw_name.get("display_fr") or raw_name.get("fr"))
        name_en = _text(raw_name.get("display_en") or raw_name.get("en"))
    else:
        name_fr, name_en = _text(raw_name), ""
    normalized: dict[str, Any] = {
        "id": entity_id,
        "slug": slug,
        "culture": _text(entity.get("culture")) or "grecque",
        "name": name_fr or slug,
        "name_i18n": {"fr": name_fr or slug, **({"en": name_en} if name_en else {})},
        "slug_i18n": {"default": slug, **({"en": slug_en} if slug_en and slug_en != slug else {})},
    }
    for field in ("alter_self", "alter_target"):
        if _text(entity.get(field)):
            normalized[field] = _text(entity[field])
    memberships = _unique(entity.get("narrative_group_ids") or [])
    if memberships:
        normalized["narrative_group_ids"] = sorted(memberships)
    return normalized


def normalize_narrative_group(group: dict[str, Any]) -> dict[str, Any]:
    group_id = _text(group.get("id"))
    labels = group.get("labels") if isinstance(group.get("labels"), dict) else {}
    name_fr = _text(labels.get("fr") or labels.get("display_fr")) or group_id
    name_en = _text(labels.get("en") or labels.get("display_en"))
    slug = extract_slug_default(group.get("slug")) or group_id
    slug_en = extract_slug_en(group.get("slug"))
    return {
        "id": group_id,
        "slug": slug,
        "kind": "group",
        "name": name_fr,
        "name_i18n": {"fr": name_fr, **({"en": name_en} if name_en else {})},
        "slug_i18n": {"default": slug, **({"en": slug_en} if slug_en and slug_en != slug else {})},
    }


def normalize_localized_passage(value: Any) -> str:
    translation = str.maketrans({dash: "-" for dash in PASSAGE_DASHES})
    return "|".join(" ".join(part.translate(translation).split()) for part in _text(value).split("|"))


def clean_sources(sources: Any, declaration_consensus: Any = True) -> list[dict[str, Any]]:
    if not isinstance(sources, list):
        return []
    result: list[dict[str, Any]] = []
    for raw in sources:
        if not isinstance(raw, dict):
            continue
        source = {
            "author": _text(raw.get("author")),
            "work": _text(raw.get("work")),
            "passage": normalize_localized_passage(raw.get("passage")),
            "consensus": declaration_consensus is not False and raw.get("consensus", True) is not False,
        }
        if source["author"] or source["work"] or source["passage"]:
            result.append(source)
    return result


def _comparison_token(value: Any) -> str:
    normalized = unicodedata.normalize("NFD", normalize_localized_passage(value))
    return "".join(char for char in normalized if unicodedata.category(char) != "Mn").lower()


def dedupe_sources(sources: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    result: dict[tuple[str, str, str, bool], dict[str, Any]] = {}
    for source in sources:
        key = (
            _comparison_token(source.get("author")),
            _comparison_token(source.get("work")),
            _comparison_token(source.get("passage")),
            source.get("consensus", True) is not False,
        )
        if key not in result:
            result[key] = copy.deepcopy(source)
            continue
        existing = result[key]
        for flag in ("source_uncertain", "target_uncertain"):
            if source.get(flag) is True:
                existing[flag] = True
        for field in ("alternative_group_ids", "grouped_with_ids", "explicit_group_ids"):
            merged = sorted(_unique([*existing.get(field, []), *source.get(field, [])]))
            if merged:
                existing[field] = merged
    return list(result.values())


def normalize_participant(participant: Any, context: str = "participant") -> dict[str, Any]:
    if not isinstance(participant, dict):
        raise ValueError(f"{context}: expected an object")
    if "one_of" in participant:
        raw_options = participant["one_of"] if isinstance(participant["one_of"], list) else [participant["one_of"]]
        options = [normalize_participant(option, f"{context}.one_of[{index}]") for index, option in enumerate(raw_options)]
        if len(options) < 2 or any(option["kind"] == "one_of" for option in options):
            raise ValueError(f"{context}: one_of requires at least two simple options")
        return {"kind": "one_of", "options": options}
    has_entity = "entity" in participant
    has_group = "group" in participant
    if has_entity == has_group:
        raise ValueError(f"{context}: expected exactly one of entity or group")
    if has_entity:
        entity_id = _text(participant.get("entity"))
        if not entity_id:
            raise ValueError(f"{context}: entity id is empty")
        return {"kind": "entity", "id": entity_id}
    raw_group = participant.get("group")
    if isinstance(raw_group, str):
        group_id, members = _text(raw_group), []
    elif isinstance(raw_group, dict):
        group_id = _text(raw_group.get("id") or raw_group.get("group_id"))
        raw_members = raw_group.get("members") or raw_group.get("member_ids") or []
        members = _unique(raw_members if isinstance(raw_members, list) else [raw_members])
    else:
        raise ValueError(f"{context}: group must be an id or object")
    if not group_id:
        raise ValueError(f"{context}: group id is empty")
    return {"kind": "group", "id": group_id, **({"member_ids": members} if members else {})}


def _participants(raw: Any, context: str) -> list[dict[str, Any]]:
    values = raw if isinstance(raw, list) else ([] if raw is None else [raw])
    return [normalize_participant(value, f"{context}[{index}]") for index, value in enumerate(values)]


def _consensus_state(declaration: dict[str, Any]) -> bool | None:
    if declaration.get("consensus") is False:
        return False
    sources = clean_sources(declaration.get("sources"), declaration.get("consensus"))
    if not sources:
        return True
    states = {source["consensus"] for source in sources}
    return None if len(states) > 1 else states.pop()


def _node(participant: dict[str, Any]) -> tuple[str, str]:
    return participant["kind"], participant["id"]


def _entity_ids(participant: dict[str, Any]) -> list[str]:
    if participant["kind"] == "entity":
        return [participant["id"]]
    if participant["kind"] == "group":
        return list(participant.get("member_ids", []))
    return []


def _decorate_sources(
    sources: list[dict[str, Any]],
    *,
    source_uncertain: bool = False,
    target_uncertain: bool = False,
    alternative_ids: Iterable[str] = (),
) -> list[dict[str, Any]]:
    result = copy.deepcopy(sources)
    alternatives = sorted(_unique(alternative_ids))
    for source in result:
        if source_uncertain:
            source["source_uncertain"] = True
        if target_uncertain:
            source["target_uncertain"] = True
        if alternatives:
            source["alternative_group_ids"] = alternatives
    return result


def _canonical_edge(edge: dict[str, Any]) -> dict[str, Any]:
    if edge["type"] not in UNDIRECTED_RELATION_TYPES:
        return edge
    left = (edge.get("source_kind", "entity"), edge["source_id"])
    right = (edge.get("target_kind", "entity"), edge["target_id"])
    if left <= right:
        return edge
    swapped = copy.deepcopy(edge)
    swapped["source_id"], swapped["target_id"] = edge["target_id"], edge["source_id"]
    swapped["source_kind"], swapped["target_kind"] = edge.get("target_kind", "entity"), edge.get("source_kind", "entity")
    for source in swapped["sources"]:
        source_uncertain = source.pop("source_uncertain", None)
        target_uncertain = source.pop("target_uncertain", None)
        if source_uncertain:
            source["target_uncertain"] = True
        if target_uncertain:
            source["source_uncertain"] = True
    return swapped


def dedupe_relations(relations: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    result: dict[tuple[str, str, str, str, str], dict[str, Any]] = {}
    for raw_edge in relations:
        edge = _canonical_edge(copy.deepcopy(raw_edge))
        key = (
            edge["type"],
            edge.get("source_kind", "entity"),
            edge["source_id"],
            edge.get("target_kind", "entity"),
            edge["target_id"],
        )
        state = edge.get("consensus")
        evidence = {True, False} if state is None else {state is not False}
        if key not in result:
            edge["_evidence"] = evidence
            edge["sources"] = dedupe_sources(edge.get("sources", []))
            result[key] = edge
        else:
            result[key]["_evidence"].update(evidence)
            result[key]["sources"] = dedupe_sources([*result[key]["sources"], *edge.get("sources", [])])
    final: list[dict[str, Any]] = []
    for edge in result.values():
        evidence = edge.pop("_evidence")
        edge["consensus"] = None if len(evidence) > 1 else next(iter(evidence))
        final.append(edge)
    return final


def _raw_graph(data: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, set[str]]]:
    entity_edges: list[dict[str, Any]] = []
    extended_edges: list[dict[str, Any]] = []
    memberships: dict[str, set[str]] = {}

    def register_group(participant: dict[str, Any]) -> None:
        if participant["kind"] == "group":
            for member_id in participant.get("member_ids", []):
                memberships.setdefault(member_id, set()).add(participant["id"])

    def append_edge(
        left: dict[str, Any],
        right: dict[str, Any],
        relation_type: str,
        declaration: dict[str, Any],
        *,
        left_uncertain: bool = False,
        right_uncertain: bool = False,
        alternatives: Iterable[str] = (),
    ) -> None:
        register_group(left)
        register_group(right)
        consensus = _consensus_state(declaration)
        sources = _decorate_sources(
            clean_sources(declaration.get("sources"), declaration.get("consensus")),
            source_uncertain=left_uncertain,
            target_uncertain=right_uncertain,
            alternative_ids=alternatives,
        )
        left_kind, left_id = _node(left)
        right_kind, right_id = _node(right)
        if (left_kind, left_id) != (right_kind, right_id):
            extended_edges.append({
                "source_id": left_id,
                "source_kind": left_kind,
                "target_id": right_id,
                "target_kind": right_kind,
                "type": relation_type,
                "consensus": consensus,
                "sources": sources,
            })
        for left_entity in _entity_ids(left):
            for right_entity in _entity_ids(right):
                if left_entity == right_entity:
                    continue
                entity_edge = {
                    "source_id": left_entity,
                    "source_kind": "entity",
                    "target_id": right_entity,
                    "target_kind": "entity",
                    "type": relation_type,
                    "consensus": consensus,
                    "sources": copy.deepcopy(sources),
                }
                entity_edges.append(entity_edge)
                extended_edges.append(copy.deepcopy(entity_edge))

    def append_undirected(participants: list[dict[str, Any]], relation_type: str, declaration: dict[str, Any]) -> None:
        definite = [participant for participant in participants if participant["kind"] != "one_of"]
        uncertain_groups = [participant for participant in participants if participant["kind"] == "one_of"]
        for left, right in combinations(definite, 2):
            append_edge(left, right, relation_type, declaration)
        for uncertain in uncertain_groups:
            options = uncertain["options"]
            for option in options:
                alternatives = [candidate["id"] for candidate in options if candidate["id"] != option["id"]]
                for definite_participant in definite:
                    append_edge(definite_participant, option, relation_type, declaration, right_uncertain=True, alternatives=alternatives)

    for index, family in enumerate(data.get("nuclear_families") or []):
        parents = _participants(family.get("parents"), f"nuclear_families[{index}].parents")
        children = _participants(family.get("children"), f"nuclear_families[{index}].children")
        definite_parents = [parent for parent in parents if parent["kind"] != "one_of"]
        definite_children = [child for child in children if child["kind"] != "one_of"]
        for parent in definite_parents:
            for child in definite_children:
                append_edge(parent, child, "parent", family)
        for uncertain in [parent for parent in parents if parent["kind"] == "one_of"]:
            for option in uncertain["options"]:
                alternatives = [candidate["id"] for candidate in uncertain["options"] if candidate["id"] != option["id"]]
                for child in definite_children:
                    append_edge(option, child, "parent", family, left_uncertain=True, alternatives=alternatives)
        append_undirected(definite_children, "sibling", family)
        append_undirected(parents, "consort", family)

    for index, declaration in enumerate(data.get("consorts") or []):
        append_undirected(_participants(declaration.get("partners"), f"consorts[{index}].partners"), "consort", declaration)
    for index, declaration in enumerate(data.get("siblings") or []):
        append_undirected(_participants(declaration.get("members"), f"siblings[{index}].members"), "sibling", declaration)

    return entity_edges, extended_edges, memberships


def _relation_output(edge: dict[str, Any], include_kinds: bool) -> dict[str, Any]:
    output: dict[str, Any] = {
        "source_id": edge["source_id"],
        "target_id": edge["target_id"],
        "type": edge["type"],
        "consensus": edge["consensus"],
        "source_texts": [
            {
                "author": source.get("author", ""),
                "work": source.get("work", ""),
                "note": source.get("passage", ""),
                "consensus": source.get("consensus", True) is not False,
                **({"source_uncertain": True} if source.get("source_uncertain") else {}),
                **({"target_uncertain": True} if source.get("target_uncertain") else {}),
                **({"alternative_group_ids": source["alternative_group_ids"]} if source.get("alternative_group_ids") else {}),
            }
            for source in edge.get("sources", [])
        ],
    }
    if include_kinds:
        output["source_kind"] = edge.get("source_kind", "entity")
        output["target_kind"] = edge.get("target_kind", "entity")
    return output


def build_graph_payload(data: dict[str, Any]) -> dict[str, Any]:
    entity_edges, extended_edges, memberships = _raw_graph(data)
    entities = [normalize_entity(entity) for entity in data.get("entities") or []]
    for entity in entities:
        group_ids = sorted({*entity.get("narrative_group_ids", []), *memberships.get(entity["id"], set())})
        if group_ids:
            entity["narrative_group_ids"] = group_ids
    relations = [_relation_output(edge, False) for edge in dedupe_relations(entity_edges)]
    extended = [_relation_output(edge, True) for edge in dedupe_relations(extended_edges)]
    return {
        "entities": entities,
        "narrative_groups": [normalize_narrative_group(group) for group in data.get("narrative_groups") or []],
        "relations": relations,
        "extended_relations": extended,
    }


def transformation_counts(data: dict[str, Any]) -> dict[str, int]:
    entity_edges, extended_edges, _ = _raw_graph(data)
    payload = build_graph_payload(data)
    declarations = sum(len(data.get(key) or []) for key in ("nuclear_families", "consorts", "siblings"))
    return {
        "declaration_count": declarations,
        "expanded_entity_relation_count": len(entity_edges),
        "expanded_relation_count": len(extended_edges),
        "graph_relation_count": len(payload["relations"]),
        "extended_graph_relation_count": len(payload["extended_relations"]),
    }
