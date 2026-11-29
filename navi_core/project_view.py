"""Deterministic public-candidate view. No network, model, executable UI or publication."""
import argparse
import html
import json
import re
from datetime import datetime
from pathlib import Path

CONTRACTS = Path(__file__).resolve().parent / "contracts"
CATALOG = json.loads((CONTRACTS / "project-view.catalog.json").read_text(encoding="utf-8"))
METRICS = CATALOG["metrics"]
REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SHA = re.compile(r"^[0-9a-f]{40}$")
CATEGORIES = {"recomp", "editor", "engineering", "portfolio"}
LAUNCHER = {"named_inputs", "legacy_game", "not_found", "unknown", "not_applicable"}
LIMIT = 1024 * 1024

def require(condition, message):
    if not condition:
        raise ValueError(message)

def shape(value, fields):
    require(isinstance(value, dict) and set(value) == set(fields), "unexpected fields")

def repo_ok(value):
    return isinstance(value, str) and REPO.fullmatch(value) and all(
        p not in (".", "..") for p in value.split("/"))

def revision(value):
    return isinstance(value, str) and bool(SHA.fullmatch(value))

def validate(snapshot, allowlist):
    shape(snapshot, ("schema_version", "kind", "projects"))
    require(type(snapshot["schema_version"]) is int and snapshot["schema_version"] == 1, "invalid schema version")
    require(snapshot["kind"] in ("synthetic", "reviewed_public_candidate"), "invalid snapshot kind")
    require(isinstance(allowlist, list) and all(repo_ok(r) for r in allowlist), "invalid explicit allowlist")
    allowed = {r.casefold() for r in allowlist}
    projects = snapshot["projects"]
    require(isinstance(projects, list) and len(projects) <= 100, "invalid project list")
    seen = set()
    for p in projects:
        shape(p, ("repository", "category", "observed_at", "metrics", "launcher_manifest", "launcher_revision"))
        require(repo_ok(p["repository"]), "invalid repository")
        key = p["repository"].casefold()
        require(key in allowed and key not in seen, "repository not approved or duplicate")
        seen.add(key)
        require(p["category"] in CATEGORIES, "invalid category")
        stamp = p["observed_at"]
        require(isinstance(stamp, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", stamp), "invalid UTC observation time")
        datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        shape(p["metrics"], METRICS)
        for name, m in p["metrics"].items():
            shape(m, ("value", "source", "revision"))
            value = m["value"]
            if value is None:
                require(m["source"] == "unavailable" and m["revision"] is None, "unknown metric must be unavailable")
            else:
                require(type(value) is int and 0 <= value <= 10**9, "invalid metric count")
                require(m["source"] == METRICS[name]["source"], "wrong metric source")
                require(revision(m["revision"]) if m["source"] != "github" else m["revision"] is None, "invalid metric revision")
        req = p["metrics"]["requirements"]
        documented = p["metrics"]["documented_verified"]
        if req["value"] is not None and documented["value"] is not None:
            require(req["revision"] == documented["revision"] and documented["value"] <= req["value"], "inconsistent inventory counts")
        require(p["launcher_manifest"] in LAUNCHER, "invalid launcher status")
        lr = p["launcher_revision"]
        require(revision(lr) if p["launcher_manifest"] in ("named_inputs", "legacy_game", "not_found") else lr is None, "invalid launcher revision")
        settings = p["metrics"]["launcher_settings"]
        if settings["value"] is not None:
            require(p["launcher_manifest"] in ("named_inputs", "legacy_game") and lr == settings["revision"], "inconsistent launcher settings")
    return snapshot

def render(snapshot, allowlist):
    validate(snapshot, allowlist)
    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
           '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">',
           '<title>NAVI Project Intelligence</title><style>body{font:16px system-ui;max-width:72rem;margin:auto;padding:1rem;color:#202632;background:#f5f7fa}article{background:white;border:1px solid #ccd3dd;border-radius:12px;padding:1rem;margin:1rem 0}summary{cursor:pointer;font-weight:bold}dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(10rem,1fr));gap:1rem}dt{font-weight:bold}dd{margin:0}a{color:#145c9e}@media(prefers-color-scheme:dark){body{background:#141821;color:#e8edf5}article{background:#212936;border-color:#526070}a{color:#8bc9ff}}</style>',
           '<h1>NAVI Project Intelligence</h1><p>Offline candidate · '+html.escape(snapshot["kind"])+' · observed metadata only, not live or certified. Unknown is not zero. Review before publication.</p>']
    for p in sorted(snapshot["projects"], key=lambda x: x["repository"].casefold()):
        repo = html.escape(p["repository"])
        out.append(f'<article><h2>{repo}</h2><p>{html.escape(p["category"])} · observed {html.escape(p["observed_at"])}</p><dl>')
        for key, spec in METRICS.items():
            m = p["metrics"][key]
            value = "Unknown" if m["value"] is None else str(m["value"])
            out.append(f'<div><dt>{html.escape(spec["label"])}</dt><dd>{value}</dd></div>')
        out.append('</dl><details><summary>Distribution and provenance</summary>')
        out.append(f'<p>Launcher manifest: {html.escape(p["launcher_manifest"])}. This is not schema, launcher or runtime verification.</p>')
        if p["launcher_revision"]:
            out.append(f'<p>Manifest observation revision: <code>{p["launcher_revision"]}</code></p>')
        if snapshot["kind"] != "synthetic":
            out.append(f'<p><a href="https://github.com/{repo}">Repository</a> · <a href="https://github.com/{repo}/issues">Issues</a> · <a href="https://github.com/{repo}/pulls">Pull requests</a></p>')
        out.append('</details></article>')
    out.append('</html>')
    return "\n".join(out)+"\n"

def read_json(path):
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    require(len(raw) <= LIMIT, "input exceeds size limit")
    return json.loads(raw)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot", type=Path)
    p.add_argument("--allowlist", required=True, type=Path)
    p.add_argument("--html", required=True, type=Path)
    args = p.parse_args()
    try:
        result = render(read_json(args.snapshot), read_json(args.allowlist))
        with args.html.open("x", encoding="utf-8") as stream:
            stream.write(result)
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        p.exit(1, "Invalid candidate or unavailable output. No publication performed.\n")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
