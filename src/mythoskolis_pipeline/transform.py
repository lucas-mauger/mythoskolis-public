from __future__ import annotations

import copy
import json
import unicodedata
from typing import Any


RELATION_SECTIONS = ("parents", "children", "siblings", "consorts")
UNDIRECTED_RELATION_TYPES = {"sibling", "consort"}
PASSAGE_DASHES = "‐‑‒–—―−"


def _normalize_text(value: Any) -> str:
    return str(value or "").strip()


def _to_unique_strings(values: list[Any]) -> list[str]:
    seen: set[str] = set()
    normalized: list[str] = []
    for value in values:
        text = _normalize_text(value)
        if not text or text in seen:
            continue
        seen.add(text)
        normalized.append(text)
    return normalized


def extract_slug_default(slug: Any) -> str:
    if isinstance(slug, str):
        return slug
    if isinstance(slug, list):
        for item in slug:
            if isinstance(item, dict) and item.get("default"):
                return str(item["default"])
        for item in slug:
            if isinstance(item, dict) and item.get("fr"):
                return str(item["fr"])
        for item in slug:
            if isinstance(item, dict) and item.get("en"):
                return str(item["en"])
    if isinstance(slug, dict):
        if slug.get("default"):
            return str(slug["default"])
        if slug.get("fr"):
            return str(slug["fr"])
        if slug.get("en"):
            return str(slug["en"])
    return ""


def extract_slug_en(slug: Any) -> str:
    if isinstance(slug, list):
        for item in slug:
            if isinstance(item, dict) and item.get("en"):
                return str(item["en"])
    if isinstance(slug, dict) and slug.get("en"):
        return str(slug["en"])
    return ""


def normalize_entity(entity: dict[str, Any]) -> dict[str, Any]:
    slug = extract_slug_default(entity.get("slug")) or _normalize_text(entity.get("id"))
    entity_id = _normalize_text(entity.get("id")) or slug
    slug_en = extract_slug_en(entity.get("slug"))
    name_raw = entity.get("name")
    if isinstance(name_raw, dict):
        name_fr = _normalize_text(
            name_raw.get("display_fr") or name_raw.get("fr") or name_raw.get("name")
        )
        name_en = _normalize_text(name_raw.get("display_en") or name_raw.get("en"))
    else:
        name_fr = _normalize_text(name_raw)
        name_en = ""
    raw_alter = _normalize_text(entity.get("alter"))
    alter_self = _normalize_text(entity.get("alter_self")) or raw_alter
    alter_target = _normalize_text(entity.get("alter_target")) or raw_alter
    normalized = {
        "id": entity_id,
        "slug": slug,
        "name": name_fr or slug,
        "name_i18n": {
            "fr": name_fr or slug,
            **({"en": name_en} if name_en else {}),
        },
        "slug_i18n": {
            "default": slug,
            **({"en": slug_en} if slug_en and slug_en != slug else {}),
        },
    }
    if alter_self:
        normalized["alter_self"] = alter_self
    if alter_target:
        normalized["alter_target"] = alter_target
    return normalized


def extract_relation_target_ids(relation: Any) -> list[str]:
    if not isinstance(relation, dict):
        return []
    raw_ids: list[Any] = []
    if isinstance(relation.get("ids"), list):
        raw_ids.extend(relation["ids"])
    elif relation.get("ids") is not None:
        raw_ids.append(relation["ids"])
    if isinstance(relation.get("id"), list):
        raw_ids.extend(relation["id"])
    elif relation.get("id") is not None:
        raw_ids.append(relation["id"])
    return _to_unique_strings(raw_ids)


def extract_relation_alternative_ids(relation: Any) -> list[str]:
    if not isinstance(relation, dict):
        return []
    raw_ids: list[Any] = []
    for field in ("uncertain", "one_of", "uncertain_target"):
        value = relation.get(field)
        if isinstance(value, list):
            raw_ids.extend(value)
        elif value is not None:
            raw_ids.append(value)
    return _to_unique_strings(raw_ids)


def extract_relation_self_uncertain_ids(relation: Any) -> list[str]:
    if not isinstance(relation, dict):
        return []
    value = relation.get("uncertain_self")
    if isinstance(value, list):
        return _to_unique_strings(value)
    if value is None:
        return []
    return _to_unique_strings([value])


def normalize_localized_passage(value: Any) -> str:
    raw = str(value or "")
    if not raw.strip():
        return ""
    translation = str.maketrans({dash: "-" for dash in PASSAGE_DASHES})
    parts = [
        " ".join(part.translate(translation).split())
        for part in raw.split("|")
    ]
    if len(parts) == 1:
        return parts[0]
    first = parts[0] if parts else ""
    second = parts[1] if len(parts) > 1 else ""
    if not first and not second:
        return ""
    if not second:
        return first
    return f"{first}|{second}"


def clean_sources(sources: Any) -> list[dict[str, Any]]:
    if not isinstance(sources, list):
        return []
    cleaned: list[dict[str, Any]] = []
    for source in sources:
        if not isinstance(source, dict):
            continue
        next_source: dict[str, Any] = {
            "author": _normalize_text(source.get("author")),
            "work": _normalize_text(source.get("work")),
            "passage": normalize_localized_passage(source.get("passage")),
            "consensus": source.get("consensus", True) is not False,
        }
        explicit_group_ids = _to_unique_strings(source.get("explicit_group_ids") or [])
        grouped_with_ids = _to_unique_strings(source.get("grouped_with_ids") or [])
        alternative_group_ids = _to_unique_strings(
            source.get("alternative_group_ids") or []
        )
        if explicit_group_ids:
            next_source["explicit_group_ids"] = explicit_group_ids
        if grouped_with_ids:
            next_source["grouped_with_ids"] = grouped_with_ids
        if alternative_group_ids:
            next_source["alternative_group_ids"] = alternative_group_ids
        if source.get("source_uncertain") is True:
            next_source["source_uncertain"] = True
        if source.get("target_uncertain") is True:
            next_source["target_uncertain"] = True
        if next_source["author"] or next_source["work"] or next_source["passage"]:
            cleaned.append(next_source)
    return cleaned


def _comparison_token(value: Any) -> str:
    text = normalize_localized_passage(value)
    normalized = unicodedata.normalize("NFD", text)
    translation = str.maketrans({dash: "-" for dash in PASSAGE_DASHES})
    return (
        "".join(char for char in normalized if unicodedata.category(char) != "Mn")
        .translate(translation)
        .lower()
        .strip()
    )


def dedupe_sources(sources: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    deduped: dict[str, dict[str, Any]] = {}
    for source in sources or []:
        key = "|".join(
            [
                _comparison_token(source.get("author")),
                _comparison_token(source.get("work")),
                _comparison_token(source.get("passage")),
                str(source.get("consensus", True) is not False),
            ]
        )
        if key not in deduped:
            deduped[key] = copy.deepcopy(source)
            continue
        existing = deduped[key]
        for field in (
            "explicit_group_ids",
            "grouped_with_ids",
            "alternative_group_ids",
        ):
            merged = sorted(
                _to_unique_strings(
                    list(existing.get(field, [])) + list(source.get(field, []))
                )
            )
            if merged:
                existing[field] = merged
            elif field in existing:
                del existing[field]
        if existing.get("source_uncertain") is True or source.get("source_uncertain") is True:
            existing["source_uncertain"] = True
        else:
            existing.pop("source_uncertain", None)
        if existing.get("target_uncertain") is True or source.get("target_uncertain") is True:
            existing["target_uncertain"] = True
        else:
            existing.pop("target_uncertain", None)
    return list(deduped.values())


def dedupe_relations(relations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    deduped: dict[str, dict[str, Any]] = {}
    for relation in relations:
        relation_type = relation.get("type")
        source_id = _normalize_text(relation.get("source_id"))
        target_id = _normalize_text(relation.get("target_id"))
        if relation_type in UNDIRECTED_RELATION_TYPES:
            pair = sorted([source_id, target_id])
            source_id, target_id = pair[0], pair[1]
        key = f"{relation_type}|{source_id}|{target_id}"
        normalized_sources = []
        for source in relation.get("sources", []):
            next_source = {
                "author": _normalize_text(source.get("author")),
                "work": _normalize_text(source.get("work")),
                "passage": normalize_localized_passage(source.get("passage")),
                "consensus": relation.get("consensus", True) is not False
                and source.get("consensus", True) is not False,
            }
            for field in (
                "explicit_group_ids",
                "grouped_with_ids",
                "alternative_group_ids",
            ):
                values = sorted(_to_unique_strings(source.get(field, [])))
                if values:
                    next_source[field] = values
            if source.get("source_uncertain") is True:
                next_source["source_uncertain"] = True
            if source.get("target_uncertain") is True:
                next_source["target_uncertain"] = True
            normalized_sources.append(next_source)
        if key not in deduped:
            deduped[key] = {
                "source_id": source_id,
                "target_id": target_id,
                "type": relation_type,
                "consensus": relation.get("consensus", True) is not False,
                "_has_consensual": relation.get("consensus", True) is not False,
                "_has_non_consensual": relation.get("consensus", True) is False,
                "sources": dedupe_sources(normalized_sources),
            }
            continue
        existing = deduped[key]
        existing["sources"] = dedupe_sources(existing.get("sources", []) + normalized_sources)
        if relation.get("consensus", True) is False:
            existing["_has_non_consensual"] = True
            existing["consensus"] = None if existing["_has_consensual"] else False
        else:
            existing["_has_consensual"] = True
            existing["consensus"] = True if not existing["_has_non_consensual"] else None
    final_relations: list[dict[str, Any]] = []
    for relation in deduped.values():
        has_consensual = relation.pop("_has_consensual")
        has_non_consensual = relation.pop("_has_non_consensual")
        relation["consensus"] = None if has_consensual and has_non_consensual else not has_non_consensual
        final_relations.append(relation)
    return final_relations


def build_relation_variants(
    explicit_ids: list[str] | None = None,
    alternative_ids: list[str] | None = None,
    uncertain_self_ids: list[str] | None = None,
    peer_mode: str = "explicit_group",
) -> list[dict[str, Any]]:
    variants: list[dict[str, Any]] = []
    seen: set[str] = set()

    def push_variant(
        target_id: str,
        peer_ids: list[str] | None = None,
        next_alternative_ids: list[str] | None = None,
        *,
        target_uncertain: bool = False,
        self_uncertain: bool = False,
    ) -> None:
        normalized_target = _normalize_text(target_id)
        if not normalized_target:
            return
        clean_peer_ids = _to_unique_strings(
            [value for value in (peer_ids or []) if _normalize_text(value) != normalized_target]
        )
        clean_alternative_ids = _to_unique_strings(
            [
                value
                for value in (next_alternative_ids or [])
                if _normalize_text(value) != normalized_target
            ]
        )
        variant = {
            "target_id": normalized_target,
            "explicit_group_ids": clean_peer_ids if peer_mode == "explicit_group" else [],
            "grouped_with_ids": clean_peer_ids if peer_mode == "grouped_with" else [],
            "alternative_group_ids": clean_alternative_ids,
            "target_uncertain": target_uncertain,
            "self_uncertain": self_uncertain,
        }
        signature = json.dumps(variant, sort_keys=True, ensure_ascii=False)
        if signature in seen:
            return
        seen.add(signature)
        variants.append(variant)

    explicit_ids = explicit_ids or []
    alternative_ids = alternative_ids or []
    uncertain_self_ids = uncertain_self_ids or []

    for explicit_id in explicit_ids:
        push_variant(
            explicit_id,
            [value for value in explicit_ids if _normalize_text(value) != _normalize_text(explicit_id)],
            alternative_ids,
        )
    for alternative_id in alternative_ids:
        push_variant(
            alternative_id,
            explicit_ids,
            [value for value in alternative_ids if _normalize_text(value) != _normalize_text(alternative_id)],
            target_uncertain=True,
        )
    for uncertain_self_id in uncertain_self_ids:
        push_variant(
            uncertain_self_id,
            explicit_ids,
            alternative_ids,
            self_uncertain=True,
        )
    return variants


def expand_relation_declarations(data: dict[str, Any]) -> list[dict[str, Any]]:
    entities_raw = data.get("entities", [])
    entities = [normalize_entity(entity) for entity in entities_raw if isinstance(entity, dict)]
    known_ids = {entity["id"] for entity in entities}
    relations: list[dict[str, Any]] = []

    def append_relation(
        source_id: str,
        target_id: str,
        relation_type: str,
        consensus: Any,
        sources: Any,
        explicit_group_ids: list[str] | None = None,
        grouped_with_ids: list[str] | None = None,
        alternative_group_ids: list[str] | None = None,
        source_uncertain: bool = False,
        target_uncertain: bool = False,
    ) -> None:
        normalized_source_id = _normalize_text(source_id)
        normalized_target_id = _normalize_text(target_id)
        if not normalized_source_id or not normalized_target_id:
            return
        if normalized_source_id not in known_ids or normalized_target_id not in known_ids:
            return
        cleaned_sources = []
        for source in clean_sources(sources):
            next_source = copy.deepcopy(source)
            if explicit_group_ids:
                next_source["explicit_group_ids"] = explicit_group_ids[:]
            if grouped_with_ids:
                next_source["grouped_with_ids"] = grouped_with_ids[:]
            if alternative_group_ids:
                next_source["alternative_group_ids"] = alternative_group_ids[:]
            if source_uncertain:
                next_source["source_uncertain"] = True
            if target_uncertain:
                next_source["target_uncertain"] = True
            cleaned_sources.append(next_source)
        relations.append(
            {
                "source_id": normalized_source_id,
                "target_id": normalized_target_id,
                "type": relation_type,
                "consensus": consensus is not False,
                "sources": cleaned_sources,
            }
        )

    for entity in entities_raw:
        if not isinstance(entity, dict):
            continue
        central_id = _normalize_text(entity.get("id"))
        if not central_id:
            continue
        relations_block = entity.get("relations") or {}

        for item in relations_block.get("parents", []) or []:
            explicit_ids = extract_relation_target_ids(item)
            alternative_ids = extract_relation_alternative_ids(item)
            uncertain_self_ids = extract_relation_self_uncertain_ids(item)
            for variant in build_relation_variants(
                explicit_ids,
                alternative_ids,
                uncertain_self_ids,
                peer_mode="grouped_with",
            ):
                append_relation(
                    variant["target_id"],
                    central_id,
                    "parent",
                    item.get("consensus"),
                    item.get("sources"),
                    variant["explicit_group_ids"],
                    variant["grouped_with_ids"],
                    variant["alternative_group_ids"],
                    variant["target_uncertain"],
                    variant["self_uncertain"],
                )

        for item in relations_block.get("children", []) or []:
            explicit_ids = extract_relation_target_ids(item)
            alternative_ids = extract_relation_alternative_ids(item)
            uncertain_self_ids = extract_relation_self_uncertain_ids(item)
            for variant in build_relation_variants(
                explicit_ids,
                alternative_ids,
                uncertain_self_ids,
                peer_mode="explicit_group",
            ):
                append_relation(
                    central_id,
                    variant["target_id"],
                    "parent",
                    item.get("consensus"),
                    item.get("sources"),
                    variant["explicit_group_ids"],
                    variant["grouped_with_ids"],
                    variant["alternative_group_ids"],
                    variant["self_uncertain"],
                    variant["target_uncertain"],
                )

        for section, relation_type in (("siblings", "sibling"), ("consorts", "consort")):
            for item in relations_block.get(section, []) or []:
                explicit_ids = extract_relation_target_ids(item)
                alternative_ids = extract_relation_alternative_ids(item)
                uncertain_self_ids = extract_relation_self_uncertain_ids(item)
                for variant in build_relation_variants(
                    explicit_ids,
                    alternative_ids,
                    uncertain_self_ids,
                    peer_mode="explicit_group",
                ):
                    other_id = variant["target_id"]
                    if not central_id or not other_id:
                        continue
                    source_id, target_id = sorted([central_id, other_id])
                    source_uncertain = (
                        (source_id == central_id and variant["self_uncertain"])
                        or (source_id == other_id and variant["target_uncertain"])
                    )
                    target_uncertain = (
                        (target_id == central_id and variant["self_uncertain"])
                        or (target_id == other_id and variant["target_uncertain"])
                    )
                    append_relation(
                        source_id,
                        target_id,
                        relation_type,
                        item.get("consensus"),
                        item.get("sources"),
                        variant["explicit_group_ids"],
                        variant["grouped_with_ids"],
                        variant["alternative_group_ids"],
                        source_uncertain,
                        target_uncertain,
                    )

    return relations


def build_graph_payload(data: dict[str, Any]) -> dict[str, Any]:
    entities_raw = data.get("entities", [])
    entities = [normalize_entity(entity) for entity in entities_raw if isinstance(entity, dict)]
    relations = dedupe_relations(expand_relation_declarations(data))
    graph_relations = []
    for relation in relations:
        graph_relations.append(
            {
                "source_id": relation["source_id"],
                "target_id": relation["target_id"],
                "type": relation["type"],
                "consensus": relation["consensus"],
                "source_texts": [
                    {
                        "author": source.get("author", ""),
                        "work": source.get("work", ""),
                        "note": source.get("passage", ""),
                        "consensus": source.get("consensus", True) is not False,
                        **(
                            {"explicit_group_ids": source["explicit_group_ids"]}
                            if source.get("explicit_group_ids")
                            else {}
                        ),
                        **(
                            {"grouped_with_ids": source["grouped_with_ids"]}
                            if source.get("grouped_with_ids")
                            else {}
                        ),
                        **(
                            {"alternative_group_ids": source["alternative_group_ids"]}
                            if source.get("alternative_group_ids")
                            else {}
                        ),
                        **({"source_uncertain": True} if source.get("source_uncertain") else {}),
                        **({"target_uncertain": True} if source.get("target_uncertain") else {}),
                    }
                    for source in relation.get("sources", [])
                ],
            }
        )
    return {"entities": entities, "relations": graph_relations}


def _stable_key(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _ordered_source_fields(source: dict[str, Any]) -> dict[str, Any]:
    ordered: dict[str, Any] = {}
    for field in (
        "author",
        "work",
        "passage",
        "consensus",
        "explicit_group_ids",
        "grouped_with_ids",
        "alternative_group_ids",
    ):
        if field not in source:
            continue
        if field == "passage":
            ordered[field] = normalize_localized_passage(source.get(field))
        elif field.endswith("_ids"):
            ordered[field] = _to_unique_strings(source.get(field, []))
        else:
            ordered[field] = source.get(field)
    for field in sorted(
        key for key in source.keys() if key not in ordered and key not in {"id", "ids"}
    ):
        ordered[field] = copy.deepcopy(source[field])
    return ordered


def _normalized_entry_for_grouping(entry: dict[str, Any]) -> dict[str, Any]:
    normalized: dict[str, Any] = {}
    for key, value in entry.items():
        if key in {"id", "ids"}:
            continue
        if key == "sources":
            normalized[key] = sorted(
                (_ordered_source_fields(source) for source in value or []),
                key=_stable_key,
            )
            continue
        if key in {"one_of", "uncertain"}:
            normalized["uncertain"] = extract_relation_alternative_ids(entry)
            continue
        normalized[key] = copy.deepcopy(value)
    return normalized


def factorize_relation_entries(entries: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    if not entries:
        return []
    grouped: dict[str, dict[str, Any]] = {}
    order: list[str] = []
    for entry in entries:
        ids = extract_relation_target_ids(entry)
        key_payload = _normalized_entry_for_grouping(entry)
        key = _stable_key(key_payload)
        if key not in grouped:
            grouped[key] = {"template": key_payload, "ids": []}
            order.append(key)
        bucket = grouped[key]
        for relation_id in ids:
            if relation_id not in bucket["ids"]:
                bucket["ids"].append(relation_id)
    factorized = []
    for key in order:
        bucket = grouped[key]
        ids = bucket["ids"]
        template = copy.deepcopy(bucket["template"])
        if len(ids) <= 1:
            factorized.append({"id": ids[0] if ids else "", **template})
        else:
            factorized.append({"ids": ids, **template})
    return factorized


def factorize_entity_relations(relations: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(relations, dict):
        return {}
    next_relations: dict[str, Any] = {
        key: copy.deepcopy(value)
        for key, value in relations.items()
        if key not in RELATION_SECTIONS
    }
    for section in RELATION_SECTIONS:
        factorized = factorize_relation_entries(relations.get(section) or [])
        if factorized:
            next_relations[section] = factorized
    return next_relations


def factorize_dataset(data: dict[str, Any]) -> dict[str, Any]:
    next_data = copy.deepcopy(data)
    next_data["entities"] = [
        {
            **copy.deepcopy(entity),
            "relations": factorize_entity_relations(entity.get("relations")),
        }
        for entity in data.get("entities", [])
        if isinstance(entity, dict)
    ]
    return next_data
