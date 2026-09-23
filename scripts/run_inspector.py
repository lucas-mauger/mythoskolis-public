from __future__ import annotations

import argparse
import copy
import json
import os
import re
import shutil
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import RLock
from urllib.parse import parse_qs, urlparse

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mythoskolis_pipeline.transform import build_graph_payload
from mythoskolis_pipeline.validation import build_validation_report

START_DOCUMENT = PROJECT_ROOT / "examples/data/demo-genealogy-start.yaml"
SOURCE_DIR = PROJECT_ROOT / "examples/source-texts"
WEB_DIR = PROJECT_ROOT / "inspector"
DEFAULT_WORKSPACE = PROJECT_ROOT / ".local-demo"
SOURCE_REF = re.compile(r"^([a-z0-9-]+)-\[(\d+):(\d+)\]$")
MAX_REQUEST_BYTES = 1_000_000
HISTORY_LIMIT = 40


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, path)


def _source_texts() -> dict[str, dict[str, str | int]]:
    catalog: dict[str, dict[str, str | int]] = {}
    for path in sorted(SOURCE_DIR.glob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        raw = path.read_text(encoding="utf-8")
        parts = raw.split("---", 2)
        if len(parts) != 3 or parts[0].strip():
            continue
        metadata = yaml.safe_load(parts[1]) or {}
        text = parts[2].removeprefix("\r\n").removeprefix("\n")
        source_id = str(metadata.get("id") or path.stem)
        catalog[source_id] = {
            "id": source_id,
            "title": str(metadata.get("display_title") or metadata.get("title") or source_id),
            "author": str(metadata.get("author_display") or metadata.get("author") or ""),
            "period": str(metadata.get("epoch") or metadata.get("part") or ""),
            "language": str(metadata.get("language") or ""),
            "length": len(text.encode("utf-16-le")) // 2,
            "text": text,
        }
    return catalog


def _citation_errors(document: dict, texts: dict[str, dict]) -> list[str]:
    errors: list[str] = []
    for section in ("nuclear_families", "consorts", "siblings"):
        for index, declaration in enumerate(document.get(section) or []):
            if not isinstance(declaration, dict):
                continue
            for source in declaration.get("sources") or []:
                if not isinstance(source, dict):
                    continue
                for field in str(source.get("passage") or "").split("|"):
                    field = field.strip()
                    match = SOURCE_REF.fullmatch(field)
                    if not match:
                        continue
                    source_id, raw_start, raw_end = match.groups()
                    item = texts.get(source_id)
                    if item is None:
                        errors.append(f"{section}[{index}] cites unknown demo text {source_id}")
                    elif int(raw_start) > int(raw_end) or int(raw_end) >= item["length"]:
                        errors.append(f"{section}[{index}] has out-of-range offsets in {field}")
    return errors


class DemoStore:
    def __init__(self, workspace: Path):
        self.workspace = workspace.resolve()
        self.document_path = self.workspace / "demo-genealogy.yaml"
        self.history_path = self.workspace / "history.json"
        self.projected_path = self.workspace / "projected.json"
        self.lock = RLock()
        self.texts = _source_texts()
        self.workspace.mkdir(parents=True, exist_ok=True)
        if not self.document_path.exists():
            shutil.copyfile(START_DOCUMENT, self.document_path)
        self.document = self._load_document()
        report = self.report(self.document)
        if report["errors"]:
            raise ValueError(f"Local demo YAML is invalid: {report['errors']}")
        if self.history_path.exists():
            history = json.loads(self.history_path.read_text(encoding="utf-8"))
            self.states = history["states"]
            self.index = history["index"]
            if not self.states or not 0 <= self.index < len(self.states):
                raise ValueError("Local demo history is inconsistent")
            if self.states[self.index]["document"] != self.document:
                self.states = self.states[: self.index + 1]
                self.states.append({"label": "Modification externe", "document": copy.deepcopy(self.document)})
                self.index = len(self.states) - 1
                self._persist_history()
        else:
            self.states = [{"label": "État initial", "document": copy.deepcopy(self.document)}]
            self.index = 0
            self._persist_history()
        self._persist_projection()

    def _load_document(self) -> dict:
        raw = yaml.safe_load(self.document_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("Local demo YAML root must be a mapping")
        return raw

    def _persist_history(self) -> None:
        _atomic_write(self.history_path, json.dumps({"states": self.states, "index": self.index}, ensure_ascii=False, indent=2) + "\n")

    def _persist_projection(self) -> None:
        _atomic_write(self.projected_path, json.dumps(build_graph_payload(self.document), ensure_ascii=False, indent=2) + "\n")

    def report(self, document: dict) -> dict:
        report = build_validation_report(document)
        report["errors"].extend(_citation_errors(document, self.texts))
        return report

    def snapshot(self) -> dict:
        with self.lock:
            graph = build_graph_payload(self.document)
            try:
                local_file = str(self.document_path.relative_to(PROJECT_ROOT))
            except ValueError:
                local_file = str(self.document_path)
            return {
                "document": copy.deepcopy(self.document),
                "graph": graph,
                "report": self.report(self.document),
                "history": {
                    "index": self.index,
                    "count": len(self.states),
                    "can_undo": self.index > 0,
                    "can_redo": self.index < len(self.states) - 1,
                    "label": self.states[self.index]["label"],
                },
                "local_file": local_file,
            }

    def save(self, document: dict, label: str = "Modification") -> dict:
        if not isinstance(document, dict):
            raise ValueError("Document must be an object")
        report = self.report(document)
        if report["errors"]:
            raise ValueError("; ".join(report["errors"]))
        with self.lock:
            if document == self.document:
                return self.snapshot()
            self.document = copy.deepcopy(document)
            self.states = self.states[: self.index + 1]
            self.states.append({"label": label[:100], "document": copy.deepcopy(self.document)})
            self.states = self.states[-HISTORY_LIMIT:]
            self.index = len(self.states) - 1
            _atomic_write(self.document_path, yaml.safe_dump(self.document, allow_unicode=True, sort_keys=False, width=1000))
            self._persist_history()
            self._persist_projection()
            return self.snapshot()

    def move_history(self, direction: int) -> dict:
        with self.lock:
            next_index = self.index + direction
            if not 0 <= next_index < len(self.states):
                raise ValueError("No history state in that direction")
            self.index = next_index
            self.document = copy.deepcopy(self.states[self.index]["document"])
            _atomic_write(self.document_path, yaml.safe_dump(self.document, allow_unicode=True, sort_keys=False, width=1000))
            self._persist_history()
            self._persist_projection()
            return self.snapshot()

    def reset(self) -> dict:
        baseline = yaml.safe_load(START_DOCUMENT.read_text(encoding="utf-8"))
        return self.save(baseline, "Retour à l’exemple initial")


def make_handler(store: DemoStore):
    class InspectorHandler(BaseHTTPRequestHandler):
        def _json(self, status: HTTPStatus, payload: dict) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _static(self, file: str, media: str) -> None:
            path = WEB_DIR / file
            body = path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", media)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            route = urlparse(self.path)
            if route.path == "/":
                return self._static("index.html", "text/html; charset=utf-8")
            if route.path == "/app.js":
                return self._static("app.js", "text/javascript; charset=utf-8")
            if route.path == "/style.css":
                return self._static("style.css", "text/css; charset=utf-8")
            if route.path == "/api/state":
                return self._json(HTTPStatus.OK, store.snapshot())
            if route.path == "/api/source-texts":
                requested_id = parse_qs(route.query).get("id", [""])[0]
                if requested_id:
                    item = store.texts.get(requested_id)
                    if item is None:
                        return self._json(HTTPStatus.NOT_FOUND, {"error": "Texte fictif introuvable"})
                    return self._json(HTTPStatus.OK, {"item": item})
                catalog = [{key: value for key, value in item.items() if key != "text"} for item in store.texts.values()]
                return self._json(HTTPStatus.OK, {"items": catalog})
            return self._json(HTTPStatus.NOT_FOUND, {"error": "Route inconnue"})

        def do_POST(self) -> None:
            route = urlparse(self.path)
            origin = self.headers.get("Origin")
            expected = f"http://127.0.0.1:{self.server.server_port}"
            if origin and origin != expected:
                return self._json(HTTPStatus.FORBIDDEN, {"error": "Origine non autorisée"})
            if self.headers.get("X-Inspector-Request") != "1" or self.headers.get_content_type() != "application/json":
                return self._json(HTTPStatus.FORBIDDEN, {"error": "Requête locale de l’Inspector requise"})
            length = int(self.headers.get("Content-Length") or 0)
            if length < 0 or length > MAX_REQUEST_BYTES:
                return self._json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "Document trop volumineux"})
            try:
                payload = json.loads(self.rfile.read(length) or b"{}")
                if route.path == "/api/save":
                    result = store.save(payload.get("document"), str(payload.get("label") or "Modification"))
                elif route.path == "/api/undo":
                    result = store.move_history(-1)
                elif route.path == "/api/redo":
                    result = store.move_history(1)
                elif route.path == "/api/reset":
                    result = store.reset()
                else:
                    return self._json(HTTPStatus.NOT_FOUND, {"error": "Route inconnue"})
                return self._json(HTTPStatus.OK, result)
            except (ValueError, TypeError, KeyError) as error:
                return self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})

        def log_message(self, format: str, *args: object) -> None:
            print("Inspector demo:", format % args)

    return InspectorHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the synthetic public YAML Inspector on loopback only")
    parser.add_argument("--port", type=int, default=4578)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("--port must be between 1024 and 65535")
    store = DemoStore(DEFAULT_WORKSPACE)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(store))
    print(f"YAML Inspector public : http://127.0.0.1:{args.port}")
    print(f"YAML éditable : {store.document_path}")
    print("Catalogue fictif :", ", ".join(store.texts))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Arrêt de l’Inspector")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
