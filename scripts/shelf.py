#!/usr/bin/env python3
"""paper-shelf maintenance tool.

papers/<Venue><Year>/<Paper>/paper.yaml is the single source of truth. Everything
else is generated from it:

  domains/<Name>/<Paper>      symlink views, one per entry in a paper's `domains`,
  orgs/<Name>/<Paper>         `orgs` and `collections` lists (README.md and other
  collections/<Name>/<Paper>  regular files in these folders are left alone)
  index.json                  catalogue read by paper-map

Commands
  link     rebuild the symlink views
  index    regenerate index.json
  check    validate paper.yaml files, views and index.json (exit 1 on problems; used in CI)
  edge     add a natural-language edge: shelf.py edge OpenVLA RT-2 "Reproduces RT-2's recipe ..."
  move     re-file a paper under another venue/year, e.g. when a preprint is accepted
  add      create a paper folder from an arXiv id

`edge`, `move` and `add` refresh what they affect themselves. PAPER arguments accept a
short name (OpenVLA), the title, an id (arxiv:2406.09246), a bare arXiv id, a folder
name, or a path to the folder.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
import sys
import unicodedata
from collections import defaultdict
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PAPERS = ROOT / "papers"
INDEX = ROOT / "index.json"
VIEWS = ("domains", "orgs", "collections")

FIELDS = ["id", "title", "short", "venue", "year", "track", "domains", "orgs", "collections",
          "tags", "pdf_available", "links", "edges", "notes"]
LIST_FIELDS = ("domains", "orgs", "collections", "tags")
EDGE_FIELDS = ("to", "says", "by")
MAX_SAYS = 400
GENERIC_PREFIXES = {"position"}  # "Position: ..." titles keep their full title as the short name
TRACKS = {"oral", "spotlight", "poster"}
ID_RE = re.compile(r"^(arxiv:\d{4}\.\d{4,5}|openreview:[\w-]+|slug:[\w.-]+)$")
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
VENUE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9-]*$")
ARXIV_ID_RE = re.compile(r"^(?:arxiv:)?(\d{4}\.\d{4,5})(?:v\d+)?$", re.I)


@dataclass
class Paper:
    folder: Path  # absolute
    data: dict

    @property
    def rel(self) -> str:
        return self.folder.relative_to(ROOT).as_posix()


def venue_dir(venue: str, year: int) -> str:
    return f"{venue.replace('-', '')}{year}"


def load() -> list[Paper]:
    return [Paper(f.parent, yaml.safe_load(f.read_text(encoding="utf-8")))
            for f in sorted(PAPERS.glob("*/*/paper.yaml"))]


# ------------------------------------------------------------------ paper.yaml I/O

def _scalar(value) -> str:
    return yaml.safe_dump(value, allow_unicode=True, width=10**6).removesuffix("\n...\n").rstrip("\n")


def dump(data: dict) -> str:
    """Canonical paper.yaml text: fixed key order, flow-style name lists, empty fields dropped."""
    fields = {k: data[k] for k in FIELDS if k in data and data[k] is not None and data[k] != [] and data[k] != {}}
    if fields.get("pdf_available") is True:
        del fields["pdf_available"]  # true is the default
    out = []
    for k, v in fields.items():
        if k in LIST_FIELDS:
            out.append(f"{k}: [{', '.join(_scalar(x) for x in v)}]")
        elif k == "notes":
            out += [f"{k}:"] + [f"  - {_scalar(x)}" for x in v]
        elif k == "links":
            out += [f"{k}:"] + [f"  {kk}: {_scalar(vv)}" for kk, vv in v.items()]
        elif k == "edges":
            out.append(f"{k}:")
            for e in v:
                keys = [kk for kk in EDGE_FIELDS if kk in e]
                out.append(f"  - {keys[0]}: {_scalar(e[keys[0]])}")
                out += [f"    {kk}: {_scalar(e[kk])}" for kk in keys[1:]]
        else:
            out.append(f"{k}: {_scalar(v)}")
    text = "\n".join(out) + "\n"
    assert yaml.safe_load(text) == fields, "paper.yaml round-trip mismatch"
    return text


def save(p: Paper) -> None:
    (p.folder / "paper.yaml").write_text(dump(p.data), encoding="utf-8")


# ------------------------------------------------------------------------ validate

def validate(p: Paper) -> list[str]:
    d, where = p.data, f"{p.rel}/paper.yaml"
    if not isinstance(d, dict):
        return [f"{where}: not a YAML mapping"]
    errs = []
    if unknown := sorted(set(d) - set(FIELDS)):
        errs.append(f"{where}: unknown field(s) {unknown}")
    for k in ("id", "title", "venue"):
        if not isinstance(d.get(k), str) or not d[k].strip():
            errs.append(f"{where}: `{k}` must be a non-empty string")
    if isinstance(d.get("id"), str) and not ID_RE.match(d["id"]):
        errs.append(f"{where}: id {d['id']!r} is not arxiv:<id>, openreview:<id> or slug:<name>")
    if isinstance(d.get("venue"), str) and not VENUE_RE.match(d["venue"]):
        errs.append(f"{where}: venue {d['venue']!r} should look like ICML, CoRL, RA-L or arXiv")
    year = d.get("year")
    if not isinstance(year, int) or isinstance(year, bool) or not 1900 <= year <= 2100:
        errs.append(f"{where}: `year` must be an integer year")
    if d.get("track") is not None and d["track"] not in TRACKS:
        errs.append(f"{where}: track {d['track']!r} not in {sorted(TRACKS)}")
    for k in LIST_FIELDS:
        v = d.get(k, [])
        if not isinstance(v, list) or not all(isinstance(x, str) and NAME_RE.match(x) for x in v):
            errs.append(f"{where}: `{k}` must be a list of folder-safe names (letters, digits, _ . -)")
        elif len(set(v)) != len(v):
            errs.append(f"{where}: `{k}` has duplicates")
    if not isinstance(d.get("pdf_available", True), bool):
        errs.append(f"{where}: `pdf_available` must be true/false")
    links = d.get("links", {})
    if not isinstance(links, dict) or not all(isinstance(u, str) and re.match(r"^https?://", u) for u in links.values()):
        errs.append(f"{where}: `links` must map names to http(s) URLs")
    notes = d.get("notes", [])
    if not isinstance(notes, list) or not all(isinstance(n, str) for n in notes):
        errs.append(f"{where}: `notes` must be a list of strings")
    short = d.get("short")
    if short is not None and (not isinstance(short, str) or not short.strip() or len(short) > 60):
        errs.append(f"{where}: `short` must be a non-empty name of at most 60 characters")
    edges = d.get("edges", [])
    if not isinstance(edges, list):
        errs.append(f"{where}: `edges` must be a list")
        edges = []
    for i, e in enumerate(edges, 1):
        at = f"{where}: edge {i}"
        if not isinstance(e, dict):
            errs.append(f"{at} must be a mapping with `to` and `says`")
            continue
        if unknown := sorted(set(e) - set(EDGE_FIELDS)):
            errs.append(f"{at}: unknown key(s) {unknown}")
        if not isinstance(e.get("to"), str) or not e["to"].strip():
            errs.append(f"{at}: `to` must name a paper (short name, folder name or id)")
        says = e.get("says")
        if not isinstance(says, str) or not says.strip():
            errs.append(f"{at}: `says` must be a sentence")
        elif "\n" in says.strip() or len(says) > MAX_SAYS:
            errs.append(f"{at}: `says` should be one sentence (one line, at most {MAX_SAYS} characters)")
        if "by" in e and (not isinstance(e["by"], str) or not NAME_RE.match(e["by"])):
            errs.append(f"{at}: `by` must be a name such as claude or a GitHub handle")
    if isinstance(d.get("venue"), str) and isinstance(year, int) and p.folder.parent.name != venue_dir(d["venue"], year):
        errs.append(f"{where}: venue/year say {venue_dir(d['venue'], year)}/ but the folder is in "
                    f"{p.folder.parent.name}/ (fix the YAML or use `shelf.py move`)")
    return errs


# --------------------------------------------------------------------------- names

def short_name(d: dict) -> str:
    """Label used in the map and in edges: `short`, else the title before ':' (e.g. OpenVLA)."""
    if d.get("short"):
        return d["short"]
    head, sep, _ = d["title"].partition(":")
    head = head.strip()
    if sep and 0 < len(head) <= 40 and head.casefold() not in GENERIC_PREFIXES:
        return head
    return d["title"]


def _norm(s: str) -> str:
    return re.sub(r"[\W_]+", "", s.casefold())


class Resolver:
    """Finds a paper from an id, bare arXiv id, folder name, short name or title (case/punctuation-insensitive)."""

    def __init__(self, papers: list[Paper]):
        self.by_id = {p.data["id"]: p for p in papers}
        self.keys: dict[str, set[str]] = defaultdict(set)
        for p in papers:
            d = p.data
            for k in (d["id"], p.folder.name, short_name(d), d["title"]):
                self.keys[_norm(k)].add(d["id"])

    def resolve(self, ref: str) -> tuple[Paper | None, str]:
        m = ARXIV_ID_RE.match(ref.strip())
        ids = self.keys.get(_norm(f"arxiv:{m.group(1)}" if m else ref), set())
        if len(ids) == 1:
            return self.by_id[next(iter(ids))], ""
        if not ids:
            return None, f"no paper matches {ref!r}"
        return None, f"{ref!r} matches several papers ({', '.join(sorted(ids))}); use the id"


def resolved_edges(papers: list[Paper]) -> list[dict]:
    r = Resolver(papers)
    out = []
    for p in sorted(papers, key=lambda p: p.data["id"]):
        for e in p.data.get("edges") or []:
            target, _ = r.resolve(e["to"])
            if target:
                out.append({"from": p.data["id"], "to": target.data["id"],
                            "says": " ".join(e["says"].split()), "by": e.get("by")})
    return out


# --------------------------------------------------------------------------- views

def expected_links(papers: list[Paper]) -> dict[Path, str]:
    want = {}
    for p in papers:
        for view in VIEWS:
            for name in p.data.get(view, []) or []:
                link = ROOT / view / name / p.folder.name
                want[link] = os.path.relpath(p.folder, link.parent)
    return want


def existing_links() -> list[Path]:
    return [e for view in VIEWS if (ROOT / view).is_dir()
            for e in sorted((ROOT / view).glob("*/*")) if e.is_symlink()]


def link(papers: list[Paper], quiet: bool = False) -> None:
    want = expected_links(papers)
    removed = added = 0
    for e in existing_links():
        if want.get(e) != os.readlink(e):
            e.unlink()
            removed += 1
    for path, target in sorted(want.items()):
        if path.is_symlink():
            continue
        if path.exists():
            sys.exit(f"Cannot create link {path.relative_to(ROOT)}: a real file/folder is in the way")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.symlink_to(target, target_is_directory=True)
        added += 1
    for view in VIEWS:  # drop view folders left with nothing in them
        for d in (ROOT / view).iterdir() if (ROOT / view).is_dir() else []:
            if d.is_dir() and not d.is_symlink() and not any(d.iterdir()):
                d.rmdir()
    if not quiet:
        print(f"link: {len(want)} links ({added} added, {removed} removed)")


# --------------------------------------------------------------------------- index

def build_index(papers: list[Paper]) -> str:
    items = []
    for p in sorted(papers, key=lambda p: p.data["id"]):
        d = p.data
        items.append({
            "id": d["id"], "title": d["title"], "short": short_name(d),
            "venue": d["venue"], "year": d["year"], "track": d.get("track"),
            **{k: d.get(k) or [] for k in LIST_FIELDS},
            "pdf_available": d.get("pdf_available", True),
            "links": d.get("links") or {}, "notes": d.get("notes") or [],
            "path": p.rel,
        })
    return json.dumps({"version": 1, "papers": items, "edges": resolved_edges(papers)},
                      ensure_ascii=False, indent=1) + "\n"


def index(papers: list[Paper], quiet: bool = False) -> None:
    INDEX.write_text(build_index(papers), encoding="utf-8")
    if not quiet:
        print(f"index: {len(papers)} papers -> {INDEX.relative_to(ROOT)}")


# --------------------------------------------------------------------------- check

def check() -> int:
    papers = load()
    errs = [e for p in papers for e in validate(p)]
    if errs:  # later checks assume well-formed records
        return report(errs)

    for key, label in ((lambda p: p.data["id"], "id"), (lambda p: p.folder.name, "folder name")):
        seen: dict[str, str] = {}
        for p in papers:
            if key(p) in seen:
                errs.append(f"duplicate {label} {key(p)!r}: {seen[key(p)]} and {p.rel}")
            seen.setdefault(key(p), p.rel)
    for venue in sorted(d for d in PAPERS.iterdir() if d.is_dir()):
        for d in sorted(x for x in venue.iterdir() if x.is_dir()):
            if not (d / "paper.yaml").exists():
                errs.append(f"{d.relative_to(ROOT)}: folder without paper.yaml")

    want = expected_links(papers)
    have = {e: os.readlink(e) for e in existing_links()}
    for path, target in sorted(want.items()):
        if path not in have:
            errs.append(f"missing link {path.relative_to(ROOT)} (run `shelf.py link`)")
        elif have[path] != target:
            errs.append(f"wrong link {path.relative_to(ROOT)} -> {have[path]} (run `shelf.py link`)")
    for path in sorted(set(have) - set(want)):
        errs.append(f"stale link {path.relative_to(ROOT)} (run `shelf.py link`)")
    for view in VIEWS:
        for entry in sorted((ROOT / view).glob("*/*")) if (ROOT / view).is_dir() else []:
            if entry.is_dir() and not entry.is_symlink():
                errs.append(f"{entry.relative_to(ROOT)}: real folder inside a view; papers belong in papers/")

    resolver, n_edges = Resolver(papers), 0
    for p in papers:
        seen: set[tuple[str, str]] = set()
        for i, e in enumerate(p.data.get("edges") or [], 1):
            n_edges += 1
            at = f"{p.rel}/paper.yaml: edge {i}"
            target, why = resolver.resolve(e["to"])
            if not target:
                errs.append(f"{at}: {why}")
                continue
            if target is p:
                errs.append(f"{at}: points at its own paper")
            key = (target.data["id"], " ".join(e["says"].split()))
            if key in seen:
                errs.append(f"{at}: duplicate of an earlier edge")
            seen.add(key)

    if not INDEX.exists() or INDEX.read_text(encoding="utf-8") != build_index(papers):
        errs.append("index.json is out of date (run `shelf.py index`)")
    return report(errs, f"ok: {len(papers)} papers, {n_edges} edges, {len(want)} view links, index.json up to date")


def report(errs: list[str], ok: str = "") -> int:
    for e in errs:
        print(f"error: {e}")
    if errs:
        print(f"{len(errs)} problem(s)")
        return 1
    print(ok)
    return 0


# ------------------------------------------------------------------ move / add

def find(papers: list[Paper], ref: str) -> Paper:
    if Path(ref).is_dir():  # a path to the paper folder
        path = Path(ref).resolve()
        if hit := next((p for p in papers if p.folder == path), None):
            return hit
    paper, why = Resolver(papers).resolve(ref)
    if not paper:
        sys.exit(why[0].upper() + why[1:])
    return paper


def cmd_edge(src_ref: str, dst_ref: str, says: str, by: str | None) -> None:
    papers = load()
    resolver = Resolver(papers)
    src, dst = find(papers, src_ref), find(papers, dst_ref)
    if src is dst:
        sys.exit("An edge connects two different papers")
    says = " ".join(says.split())
    existing = src.data.get("edges") or []
    if any(resolver.resolve(e["to"])[0] is dst and " ".join(e["says"].split()) == says for e in existing):
        sys.exit("That edge already exists")
    # Store the most readable name that still points at exactly this paper.
    to = next(c for c in (short_name(dst.data), dst.folder.name, dst.data["id"]) if resolver.resolve(c)[0] is dst)
    edge = {"to": to, "says": says} | ({"by": by} if by else {})
    src.data["edges"] = existing + [edge]
    if errs := validate(src):
        sys.exit("\n".join(errs))
    save(src)
    index(load(), quiet=True)
    print(f"{short_name(src.data)} -> {short_name(dst.data)}: {says}\n  saved in {src.rel}/paper.yaml; index.json updated")


def refresh() -> None:
    papers = load()
    link(papers, quiet=True)
    index(papers, quiet=True)


def move_folder(old: Path, dest: Path) -> None:
    """git mv when the folder holds tracked files (keeps the rename in history), else a plain rename.
    Either way the whole directory is renamed, so untracked PDFs travel with it."""
    tracked = subprocess.run(["git", "ls-files", "--", str(old)], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dest.parent.mkdir(parents=True, exist_ok=True)
    if tracked:
        r = subprocess.run(["git", "mv", str(old), str(dest)], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"git mv failed: {r.stderr.strip()}")
    else:
        old.rename(dest)
    if not any(old.parent.iterdir()):
        old.parent.rmdir()


def cmd_move(ref: str, venue: str, year: int, track: str | None) -> None:
    p = find(load(), ref)
    dest = PAPERS / venue_dir(venue, year) / p.folder.name
    if dest.exists():
        sys.exit(f"{dest.relative_to(ROOT)} already exists")
    old = p.folder
    p.data.update(venue=venue, year=year, track=track)
    if errs := validate(Paper(dest, p.data)):
        sys.exit("\n".join(errs))
    move_folder(old, dest)  # move first: if it fails, nothing has changed yet
    save(Paper(dest, p.data))
    refresh()
    print(f"moved {old.relative_to(ROOT)} -> {dest.relative_to(ROOT)}; links and index.json updated")


def folder_name(title: str) -> str:
    t = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    t = re.sub(r"\s*:\s+", " - ", t)
    t = re.sub(r"[^A-Za-z0-9 ._-]", "", t)
    return re.sub(r"\s+", "_", t.strip())[:150].rstrip("_.-")


def http_get(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "paper-shelf/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"{url}: HTTP {e.code}" + (" (no such arXiv paper?)" if e.code == 404 else ""))
    except urllib.error.URLError as e:
        sys.exit(f"{url}: {e.reason}")


def fetch_arxiv(arxiv_id: str) -> dict:
    # The abs page's citation_* meta tags (the export.arxiv.org API refuses some networks).
    page = http_get(f"https://arxiv.org/abs/{arxiv_id}").decode("utf-8", "replace")
    m = re.search(r'<meta name="citation_title" content="([^"]*)"', page)
    if not m or not m.group(1).strip():
        sys.exit(f"Could not read a title from https://arxiv.org/abs/{arxiv_id}")
    # YYMM in the id is the first-submission month, so the year needs no extra lookup.
    return {"title": " ".join(html.unescape(m.group(1)).split()), "year": 2000 + int(arxiv_id[:2])}


def cmd_add(ref: str, venue: str, year: int | None, track: str | None, domains: list[str],
            orgs: list[str], collections: list[str], tags: list[str], pdf: bool) -> None:
    m = ARXIV_ID_RE.match(ref)
    if not m:
        sys.exit(f"{ref!r} is not an arXiv id like 2406.09246")
    aid = m.group(1)
    papers = load()
    if clash := next((p for p in papers if p.data["id"] == f"arxiv:{aid}"), None):
        sys.exit(f"Already on the shelf: {clash.rel}")
    if venue != "arXiv" and year is None:
        sys.exit("--year is required for a conference venue")
    meta = fetch_arxiv(aid)
    year = year or meta["year"]
    name = folder_name(meta["title"])
    if any(p.folder.name == name for p in papers):
        sys.exit(f"A paper folder named {name} already exists")
    data = {"id": f"arxiv:{aid}", "title": meta["title"], "venue": venue, "year": year, "track": track,
            "domains": domains, "orgs": orgs, "collections": collections, "tags": tags,
            "links": {"arxiv": f"https://arxiv.org/abs/{aid}", "pdf": f"https://arxiv.org/pdf/{aid}"}}
    p = Paper(PAPERS / venue_dir(venue, year) / name, data)
    if errs := validate(p):
        sys.exit("\n".join(errs))
    p.folder.mkdir(parents=True)
    save(p)
    if pdf:
        target = p.folder / f"{name}__arXiv-{aid}.pdf"
        target.write_bytes(http_get(data["links"]["pdf"], timeout=120))
    refresh()
    print(f"added {p.rel}{' (+PDF)' if pdf else ''}; links and index.json updated")


# ---------------------------------------------------------------------------- main

def names(s: str) -> list[str]:
    return [x.strip() for x in s.split(",") if x.strip()]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("link", help="rebuild domains/, orgs/, collections/ symlinks")
    sub.add_parser("index", help="regenerate index.json")
    sub.add_parser("check", help="validate everything (CI)")
    ed = sub.add_parser("edge", help="add an edge: FROM relates to TO as SAYS")
    ed.add_argument("src", metavar="FROM")
    ed.add_argument("dst", metavar="TO")
    ed.add_argument("says", metavar="SAYS", help="one sentence describing the connection")
    ed.add_argument("--by", help="who wrote it if not you, e.g. claude (shown dashed in paper-map)")
    mv = sub.add_parser("move", help="re-file a paper under another venue/year")
    mv.add_argument("paper")
    mv.add_argument("venue", help="e.g. CoRL, ICML, RA-L, arXiv")
    mv.add_argument("year", type=int)
    mv.add_argument("--track", choices=sorted(TRACKS))
    ad = sub.add_parser("add", help="add a paper from arXiv")
    ad.add_argument("arxiv_id")
    ad.add_argument("--domains", type=names, default=[], help="comma-separated, e.g. VLA,RL")
    ad.add_argument("--orgs", type=names, default=[])
    ad.add_argument("--collections", type=names, default=[])
    ad.add_argument("--tags", type=names, default=[])
    ad.add_argument("--venue", default="arXiv")
    ad.add_argument("--year", type=int)
    ad.add_argument("--track", choices=sorted(TRACKS))
    ad.add_argument("--pdf", action="store_true", help="also download the arXiv PDF (gitignored)")
    a = ap.parse_args()

    if a.cmd == "link":
        link(load())
    elif a.cmd == "index":
        index(load())
    elif a.cmd == "check":
        sys.exit(check())
    elif a.cmd == "edge":
        cmd_edge(a.src, a.dst, a.says, a.by)
    elif a.cmd == "move":
        cmd_move(a.paper, a.venue, a.year, a.track)
    elif a.cmd == "add":
        cmd_add(a.arxiv_id, a.venue, a.year, a.track, a.domains, a.orgs, a.collections, a.tags, a.pdf)


if __name__ == "__main__":
    main()
