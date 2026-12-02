#!/usr/bin/env python3
"""One-off migration of paper-shelf to the venue-based layout.

Target layout
  papers/<Venue><Year>/<Paper_Title>/paper.yaml          canonical home of every paper
  domains/<Name>/  orgs/<Name>/  collections/<Name>/     symlink views (built by shelf.py)

Dry run (default): parse every source.txt / NO_PDF_AVAILABLE.txt, normalise the venue
line, merge duplicates, derive domains/orgs/collections from the current location, and
optionally write a review plan (--plan). Nothing in the repo is touched.

--apply: perform the plan with `git mv` (untracked PDFs travel with their folder), write
paper.yaml, drop the old metadata files, and relocate READMEs/slides. Requires no
uncommitted changes to tracked files. Try it on a copy first with --root.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import yaml

SOURCE_DIRS = ["ICML2026", "VLA", "NVIDIA", "VLA_RL", "LongHorizon", "VLAStudy"]
META_FILES = ("source.txt", "NO_PDF_AVAILABLE.txt")

CONFERENCES = ["ICML", "ICLR", "NeurIPS", "CoRL", "RSS", "ICRA", "IROS", "CVPR", "ICCV", "ECCV", "AAAI", "IJCAI"]
JOURNALS = {"IEEE RA-L": "RA-L"}

# ICML2026/<Category>/ is flattened away, so the category survives as a domain.
ICML_CATEGORY_DOMAIN = {
    "LLM_Reasoning": "LLM",
    "Multimodal_Vision": "Multimodal",
    "Robotics": "Robotics",
    "Agents_Benchmarks": "Agents",
    "Reinforcement_Learning": "RL",
    "Theory_World_Modeling": "WM",
    "Spatial_3D_Vision": "3DVision",
    "Causality": "Causality",
    "Interpretability_Memory": "Interpretability",
    "Trustworthiness_Hallucination": "Trustworthiness",
}

# LongHorizon/VLA/<Sub>/ -> (extra domains, fine-grained tags)
LONGHORIZON_VLA_SUB = {
    "Memory": ([], ["memory"]),
    "Hierarchical": ([], ["hierarchical"]),
    "Recovery": ([], ["recovery"]),
    "Benchmarks": ([], ["benchmark"]),
    "WorldModel": (["WM"], []),
}

# Org and study-set shelves say nothing about topic, so these are hand-picked from the
# titles. They are flagged in the plan for review.
SUGGESTED_DOMAINS = {
    # NVIDIA/
    "Cosmos-Reason1_-_From_Physical_Common_Sense_To_Embodied_Reasoning": ["VLM"],
    "Cosmos_3_-_Omnimodal_World_Models_for_Physical_AI": ["WM"],
    "Cosmos_World_Foundation_Model_Platform_for_Physical_AI": ["WM"],
    "World_Simulation_with_Video_Foundation_Models_for_Physical_AI_Cosmos-Predict25": ["WM"],
    "DreamGen_-_Unlocking_Generalization_in_Robot_Learning_through_Video_World_Models": ["WM", "Robotics"],
    "World_Action_Models_are_Zero-shot_Policies_DreamZero": ["WM", "VLA"],
    "GR00T_N1_-_An_Open_Foundation_Model_for_Generalist_Humanoid_Robots": ["VLA"],
    "EgoScale_-_Scaling_Dexterous_Manipulation_with_Diverse_Egocentric_Human_Data": ["Robotics"],
    "ENPIRE_-_Agentic_Robot_Policy_Self-Improvement_in_the_Real_World": ["Robotics"],
    "HOVER_-_Versatile_Neural_Whole-Body_Controller_for_Humanoid_Robots": ["Robotics"],
    "Isaac_Lab_-_A_GPU-Accelerated_Simulation_Framework_for_Multi-Modal_Robot_Learning": ["Robotics"],
    "MimicGen_-_A_Data_Generation_System_for_Scalable_Robot_Learning_using_Human_Demonstrations": ["Robotics"],
    "DexMimicGen_-_Automated_Data_Generation_for_Bimanual_Dexterous_Manipulation_via_Imitation_Learning": ["Robotics"],
    "Eureka_-_Human-Level_Reward_Design_via_Coding_Large_Language_Models": ["RL"],
    "FoundationPose_-_Unified_6D_Pose_Estimation_and_Tracking_of_Novel_Objects": ["3DVision"],
    "Describe_Anything_-_Detailed_Localized_Image_and_Video_Captioning": ["VLM"],
    "Llama-Nemotron_-_Efficient_Reasoning_Models": ["LLM"],
    "Megatron-LM_-_Training_Multi-Billion_Parameter_Language_Models_Using_Model_Parallelism": ["LLM"],
    # VLA_RL/
    "Advantage-Weighted_Regression_-_Simple_and_Scalable_Off-Policy_Reinforcement_Learning": ["RL"],
    "Pi-star-0.6_-_a_VLA_That_Learns_From_Experience": ["VLA", "RL"],
    "Learning_to_Fold_-_Prizewinning_Solution_at_LeHome_Challenge_2026": ["VLA", "RL"],
}

# Shelf-level files that are not papers: (old path, new path).
EXTRA_MOVES = [
    ("ICML2026/README.md", "papers/ICML2026/README.md"),
    ("ICML2026/report.md", "papers/ICML2026/report.md"),
    ("VLA/README.md", "domains/VLA/README.md"),
    ("LongHorizon/README.md", "domains/LongHorizon/README.md"),
    ("NVIDIA/README.md", "orgs/NVIDIA/README.md"),
    ("VLA_RL/README.md", "collections/VLA_RL/README.md"),
    ("VLA_RL/review_slides.md", "collections/VLA_RL/review_slides.md"),
    ("VLA_RL/review_slides.html", "collections/VLA_RL/review_slides.html"),
    ("VLA_RL/review_slides.pdf", "collections/VLA_RL/review_slides.pdf"),  # untracked
    ("VLAStudy/README.md", "collections/VLAStudy/README.md"),
]
# The root .gitignore already covers these.
OBSOLETE = ["LongHorizon/.gitignore", "VLAStudy/.gitignore"]

LINK_RE = re.compile(r"^([A-Za-z][\w .-]*?):\s*(https?://\S+)\s*$")
ARXIV_RE = re.compile(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})")
OPENREVIEW_RE = re.compile(r"openreview\.net/(?:forum|pdf)\?id=([\w-]+)")
YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
CONF_RE = re.compile(rf"^({'|'.join(CONFERENCES)})\s+(\d{{4}})(?:\s+(Oral|Spotlight|Poster))?", re.I)
CLEAN_CONF_RE = re.compile(rf"^({'|'.join(CONFERENCES)}) \d{{4}}(?: (?:Oral|Spotlight))?$")
CLEAN_ARXIV_RE = re.compile(r"^arXiv preprint \([A-Z][a-z]{2} \d{4}\)$")


@dataclass
class Paper:
    src: Path  # paper folder, relative to the repo root
    meta_files: list[str]
    title: str
    venue_raw: str
    links: dict[str, str]
    notes: list[str]
    pdf_available: bool
    id: str = ""
    venue: str = ""
    year: int = 0
    track: str | None = None
    domains: list[str] = field(default_factory=list)
    orgs: list[str] = field(default_factory=list)
    collections: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    merged_from: list[Path] = field(default_factory=list)
    duplicate_of: Paper | None = None

    @property
    def venue_dir(self) -> str:
        return f"{self.venue.replace('-', '')}{self.year}"

    @property
    def dest(self) -> Path:
        if self.duplicate_of:
            return self.duplicate_of.dest
        return Path("papers") / self.venue_dir / self.src.name


# --------------------------------------------------------------------------- parsing

def parse(root: Path, folder: Path) -> Paper:
    present = [m for m in META_FILES if (folder / m).exists()]
    meta = present[0]  # source.txt wins when both exist
    lines = [l.strip() for l in (folder / meta).read_text(encoding="utf-8").splitlines() if l.strip()]
    links: dict[str, str] = {}
    notes: list[str] = []
    for line in lines[2:]:
        m = LINK_RE.match(line)
        key = m.group(1).strip().lower().replace(" ", "_") if m else None
        if m and key not in links:
            links[key] = m.group(2)
        else:
            notes.append(line)
    if len(present) > 1:  # e.g. a withdrawn preprint: NO_PDF_AVAILABLE.txt is just a note
        notes += [l.strip() for l in (folder / present[1]).read_text(encoding="utf-8").splitlines() if l.strip()]
    p = Paper(src=folder.relative_to(root), meta_files=present, title=lines[0],
              venue_raw=lines[1].rstrip("."), links=links, notes=notes,
              pdf_available="NO_PDF_AVAILABLE.txt" not in present)
    if len(present) > 1:
        p.flags.append("had both source.txt and NO_PDF_AVAILABLE.txt (merged)")

    arxiv = next((m.group(1) for u in links.values() if (m := ARXIV_RE.search(u))), None)
    openreview = next((m.group(1) for u in links.values() if (m := OPENREVIEW_RE.search(u))), None)
    if arxiv:
        p.id = f"arxiv:{arxiv}"
    elif openreview:
        p.id = f"openreview:{openreview}"
    else:
        p.id = f"slug:{folder.name}"
        p.flags.append("no arXiv/OpenReview id")

    normalize_venue(p, arxiv)
    classify(p)
    return p


def normalize_venue(p: Paper, arxiv: str | None) -> None:
    raw = p.venue_raw
    arxiv_year = 2000 + int(arxiv[:2]) if arxiv else None
    journal = next((j for j in JOURNALS if raw.startswith(j)), None)
    if m := CONF_RE.match(raw):
        p.venue = next(c for c in CONFERENCES if c.lower() == m.group(1).lower())
        p.year = int(m.group(2))
        p.track = m.group(3).lower() if m.group(3) else None
        clean = bool(CLEAN_CONF_RE.match(raw))
    elif journal:
        years = YEAR_RE.findall(raw)
        p.venue, p.year = JOURNALS[journal], int(years[0]) if years else 0
        clean = raw == f"{journal} {p.year}"
    else:
        stated = [int(y) for y in YEAR_RE.findall(raw)]
        p.venue = "arXiv"
        p.year = arxiv_year or (stated[0] if stated else 0)
        clean = bool(CLEAN_ARXIV_RE.match(raw))
        if not raw.lower().startswith("arxiv preprint"):
            p.flags.append("venue not a conference -> arXiv bucket")
        if stated and arxiv_year and stated[0] != arxiv_year:
            p.flags.append(f"stated year {stated[0]} != arXiv id year {arxiv_year}")
        if "withdrawn" in raw.lower():
            p.flags.append("withdrawn")
    if not clean:
        p.notes.insert(0, f"venue: {raw}")
    if not p.year:
        p.flags.append("no year")


def classify(p: Paper) -> None:
    parts, name = p.src.parts, p.src.name
    top = parts[0]
    if top == "ICML2026":
        category = parts[2] if parts[1] == "Spotlights" else parts[1]
        p.domains = [ICML_CATEGORY_DOMAIN[category]]
    elif top == "VLA":
        p.domains = ["VLA"]
    elif top == "VLAStudy":
        p.collections, p.domains = ["VLAStudy"], ["VLA"]
    elif top == "LongHorizon":
        p.domains = ["LongHorizon", parts[1]]
        if len(parts) > 3:  # LongHorizon/VLA/<Sub>/<Paper>
            extra_domains, tags = LONGHORIZON_VLA_SUB[parts[2]]
            p.domains += extra_domains
            p.tags += tags
    elif top in ("NVIDIA", "VLA_RL"):
        if top == "NVIDIA":
            p.orgs = ["NVIDIA"]
        else:
            p.collections = ["VLA_RL"]
        if name in SUGGESTED_DOMAINS:
            p.domains = list(SUGGESTED_DOMAINS[name])
            p.flags.append("domains hand-picked")
        else:
            p.flags.append("no domain")
    else:
        raise ValueError(f"unknown source dir: {p.src}")


# ------------------------------------------------------------------------ dedupe

def has_pdf(root: Path, folder: Path) -> bool:
    return any(f.suffix == ".pdf" for f in (root / folder).iterdir())


def norm_title(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", t.lower())


def merge_duplicates(root: Path, papers: list[Paper]) -> None:
    # Same paper = same id, or same title at the same venue+year (ICML lists some
    # papers under both Orals and Spotlights, sometimes with different links).
    parent = list(range(len(papers)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    first_seen: dict[tuple, int] = {}
    for i, p in enumerate(papers):
        for key in (("id", p.id), ("title", norm_title(p.title), p.venue, p.year)):
            if key in first_seen:
                parent[find(i)] = find(first_seen[key])
            else:
                first_seen[key] = i
    groups: dict[int, list[Paper]] = defaultdict(list)
    for i, p in enumerate(papers):
        groups[find(i)].append(p)

    for group in groups.values():
        if len(group) < 2:
            continue
        # Prefer a real venue over arXiv, oral over spotlight, a local PDF, and the
        # "Title_-_Subtitle" folder-name convention.
        keep = max(group, key=lambda p: (p.venue != "arXiv", p.track == "oral", p.track == "spotlight",
                                         has_pdf(root, p.src), "_-_" in p.src.name))
        for dup in group:
            if dup is keep:
                continue
            dup.duplicate_of = keep
            keep.merged_from.append(dup.src)
            for attr in ("domains", "orgs", "collections", "tags"):
                merged = getattr(keep, attr)
                merged += [v for v in getattr(dup, attr) if v not in merged]
            for k, v in dup.links.items():
                keep.links.setdefault(k, v)
            keep.notes += [n for n in dup.notes if n not in keep.notes and not n.startswith("venue:")]
            if dup.venue_raw != keep.venue_raw:
                keep.notes.append(f"also listed as: {dup.venue_raw}")
            keep.pdf_available |= dup.pdf_available
        best_id = min((p.id for p in group), key=lambda i: ("arxiv:", "openreview:", "slug:").index(i.split(":")[0] + ":"))
        if best_id != keep.id:
            keep.id = best_id
            keep.flags = [f for f in keep.flags if f != "no arXiv/OpenReview id"]
        keep.flags.append(f"merged {len(group) - 1} duplicate(s)")

    by_title: dict[str, set[str]] = defaultdict(set)
    for p in papers:
        if not p.duplicate_of:
            by_title[norm_title(p.title)].add(p.id)
    for p in papers:
        if not p.duplicate_of and len(by_title[norm_title(p.title)]) > 1:
            p.flags.append("same title as a paper with a different id")


# -------------------------------------------------------------------------- output

def q(value) -> str:
    return yaml.safe_dump(value, allow_unicode=True, width=10**6).removesuffix("\n...\n").rstrip("\n")


def to_yaml(p: Paper) -> str:
    fields = {
        "id": p.id, "title": p.title, "venue": p.venue, "year": p.year, "track": p.track,
        "domains": p.domains, "orgs": p.orgs, "collections": p.collections, "tags": p.tags,
        "pdf_available": None if p.pdf_available else False,
        "links": p.links, "notes": p.notes,
    }
    fields = {k: v for k, v in fields.items() if v is not None and v != [] and v != {}}
    out = []
    for k, v in fields.items():
        if isinstance(v, list) and k != "notes":
            out.append(f"{k}: [{', '.join(q(x) for x in v)}]")
        elif isinstance(v, list):
            out += [f"{k}:"] + [f"  - {q(x)}" for x in v]
        elif isinstance(v, dict):
            out += [f"{k}:"] + [f"  {kk}: {q(vv)}" for kk, vv in v.items()]
        else:
            out.append(f"{k}: {q(v)}")
    text = "\n".join(out) + "\n"
    if yaml.safe_load(text) != fields:
        raise ValueError(f"YAML round-trip mismatch for {p.src}")
    return text


def counts_table(counter: Counter, head: str) -> list[str]:
    rows = [f"| {head} | papers |", "|---|---:|"]
    rows += [f"| `{k}` | {n} |" for k, n in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))]
    return rows


def write_plan(papers: list[Paper], path: Path) -> None:
    primaries = [p for p in papers if not p.duplicate_of]
    L = [f"# paper-shelf migration plan (dry run, {date.today()})", ""]
    L += [f"- Paper folders found: **{len(papers)}**",
          f"- Unique papers after merging duplicates: **{len(primaries)}**",
          f"- Without a local-or-public PDF (`pdf_available: false`): {sum(not p.pdf_available for p in primaries)}",
          ""]
    L += ["## Venue folders", ""] + counts_table(Counter(p.venue_dir for p in primaries), "papers/<folder>") + [""]
    L += ["## Views", ""]
    for attr in ("domains", "orgs", "collections"):
        L += [f"### {attr}/", ""] + counts_table(Counter(v for p in primaries for v in getattr(p, attr)), attr) + [""]
    L += ["### tags (in paper.yaml only, no folders)", ""] + counts_table(Counter(t for p in primaries for t in p.tags), "tag") + [""]

    L += ["## Needs review", ""]
    L += ["### Venue lines that were not a clean match (original kept as a `venue:` note)", "",
          "| original line | -> folder | track | papers |", "|---|---|---|---:|"]
    lossy = Counter((p.venue_raw, p.venue_dir, p.track or "") for p in papers if any(n.startswith("venue:") for n in p.notes))
    L += [f"| {raw} | `{d}` | {t} | {n} |" for (raw, d, t), n in sorted(lossy.items(), key=lambda kv: kv[0][1])] + [""]
    L += ["### Duplicates merged", "", "| kept | merged into it | resulting track |", "|---|---|---|"]
    L += [f"| `{p.src}` | {'<br>'.join(f'`{m}`' for m in p.merged_from)} | {p.track or p.venue} |"
          for p in primaries if p.merged_from] + [""]
    L += ["### Hand-picked domains (org / study-set shelves)", "", "| paper | domains |", "|---|---|"]
    L += [f"| `{p.src}` | {', '.join(p.domains) or '-'} |" for p in primaries if "domains hand-picked" in p.flags] + [""]
    other = [p for p in primaries if any(f not in ("domains hand-picked",) and not f.startswith("merged") for f in p.flags)]
    L += ["### Other flags", "", "| paper | flags |", "|---|---|"]
    L += [f"| `{p.src}` | {'; '.join(f for f in p.flags if f != 'domains hand-picked' and not f.startswith('merged'))} |"
          for p in other] + [""]
    L += ["### ICML category -> domain", "", "| category | domain |", "|---|---|"]
    L += [f"| {c} | `{d}` |" for c, d in ICML_CATEGORY_DOMAIN.items()] + [""]
    L += ["### Non-paper files", "", "| from | to |", "|---|---|"]
    L += [f"| `{a}` | `{b}` |" for a, b in EXTRA_MOVES] + [f"| `{a}` | (deleted; root .gitignore covers it) |" for a in OBSOLETE] + [""]

    L += ["## Sample paper.yaml", ""]
    samples = [next(p for p in primaries if p.src.parts[0] == top) for top in ("VLA", "ICML2026", "LongHorizon")]
    samples.append(next(p for p in primaries if not p.pdf_available))
    for p in samples:
        L += [f"`{p.dest}/paper.yaml`", "", "```yaml", to_yaml(p).rstrip(), "```", ""]

    L += ["## Full table", "", "| # | old folder | new folder | id | domains | orgs / collections | tags |", "|---:|---|---|---|---|---|---|"]
    for i, p in enumerate(sorted(papers, key=lambda p: (str(p.dest), p.duplicate_of is not None)), 1):
        new = f"`{p.dest}`" + (" *(merge)*" if p.duplicate_of else "")
        L.append(f"| {i} | `{p.src}` | {new} | {p.id} | {', '.join(p.domains)} | "
                 f"{', '.join(p.orgs + p.collections)} | {', '.join(p.tags)} |")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- apply

def git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True)


def is_tracked(root: Path, path: Path) -> bool:
    return subprocess.run(["git", "ls-files", "--error-unmatch", str(path)], cwd=root,
                          capture_output=True).returncode == 0


def move(root: Path, src: Path, dst: Path) -> None:
    (root / dst).parent.mkdir(parents=True, exist_ok=True)
    if is_tracked(root, src):
        git(root, "mv", str(src), str(dst))
    else:
        shutil.move(root / src, root / dst)


def apply(root: Path, papers: list[Paper]) -> None:
    if subprocess.run(["git", "diff", "--quiet", "HEAD"], cwd=root).returncode:
        sys.exit("Tracked files have uncommitted changes; commit or stash them first.")
    for p in papers:
        if not p.duplicate_of and (root / p.dest).exists():
            sys.exit(f"Destination already exists: {p.dest}")

    for p in (p for p in papers if not p.duplicate_of):
        (root / p.dest).parent.mkdir(parents=True, exist_ok=True)
        git(root, "mv", str(p.src), str(p.dest))  # renames the whole folder, PDFs included
        (root / p.dest / "paper.yaml").write_text(to_yaml(p), encoding="utf-8")
        for m in p.meta_files:
            git(root, "rm", "-q", "-f", str(p.dest / m))  # file was just staged by git mv
        git(root, "add", str(p.dest / "paper.yaml"))

    leftovers: list[Path] = []
    for dup in (p for p in papers if p.duplicate_of):
        for m in dup.meta_files:
            git(root, "rm", "-q", "-f", str(dup.src / m))
        folder = root / dup.src
        for f in sorted(folder.iterdir()) if folder.exists() else []:
            target = dup.dest / f.name
            if (root / target).exists():
                leftovers.append(dup.src / f.name)
            else:
                move(root, dup.src / f.name, target)

    for src, dst in EXTRA_MOVES:
        if (root / src).exists():
            move(root, Path(src), Path(dst))
    for f in OBSOLETE:
        if (root / f).exists():
            git(root, "rm", "-q", f)

    for d in SOURCE_DIRS:  # prune folders emptied by the moves
        for dirpath, _, _ in sorted(os.walk(root / d), key=lambda w: -len(w[0])):
            if not os.listdir(dirpath):
                os.rmdir(dirpath)
    remaining = [f.relative_to(root) for d in SOURCE_DIRS if (root / d).exists()
                 for f in (root / d).rglob("*") if f.is_file()]
    print(f"Applied: {sum(not p.duplicate_of for p in papers)} papers moved, "
          f"{sum(bool(p.duplicate_of) for p in papers)} duplicates merged.")
    for f in leftovers + remaining:
        print(f"  left in place (review by hand): {f}")


# ---------------------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--plan", type=Path, help="write the review plan (markdown) to this file")
    ap.add_argument("--apply", action="store_true", help="perform the migration")
    args = ap.parse_args()
    root = args.root.resolve()

    folders = sorted({f.parent for d in SOURCE_DIRS for m in META_FILES for f in (root / d).rglob(m)})
    papers = [parse(root, f) for f in folders]
    merge_duplicates(root, papers)

    dests = Counter(p.dest for p in papers if not p.duplicate_of)
    clashes = [d for d, n in dests.items() if n > 1]
    if clashes:
        sys.exit("Different papers would land in the same folder:\n  " + "\n  ".join(map(str, clashes)))
    for p in papers:
        if not p.duplicate_of:
            to_yaml(p)  # validates every record before anything moves

    primaries = [p for p in papers if not p.duplicate_of]
    print(f"{len(papers)} paper folders -> {len(primaries)} unique papers "
          f"({len(papers) - len(primaries)} duplicates merged)")
    print("venue folders:", dict(Counter(p.venue_dir for p in primaries).most_common()))
    print("domains:", dict(Counter(d for p in primaries for d in p.domains).most_common()))
    if args.plan:
        write_plan(papers, args.plan)
        print(f"plan written to {args.plan}")
    if args.apply:
        apply(root, papers)


if __name__ == "__main__":
    main()
