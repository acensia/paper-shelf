# paper-shelf

A personal shelf of machine-learning research papers. Every paper has exactly one home, filed by
**venue and year**. Topic, organization and study-set folders are symlink views onto those homes,
generated from each paper's metadata.

The shelf is also the data source for [paper-map](https://github.com/acensia/paper-map), which reads
`index.json`.

## Layout

```
.
├── papers/                          ← the real paper folders, by venue + year
│   ├── ICML2026/
│   │   ├── README.md · report.md    ← venue notes
│   │   └── <Paper_Title>/
│   │       ├── paper.yaml
│   │       └── <Paper_Title>__arXiv-<id>.pdf   (gitignored)
│   ├── CoRL2024/ · RSS2025/ · ICRA2025/ · RAL2025/ · …
│   └── arXiv2026/ · arXiv2025/ · …  ← preprints, moved once accepted
├── domains/<Topic>/                 ← symlinks: VLA, RL, WM, LLM, VLM, Robotics, LongHorizon, …
├── orgs/<Org>/                      ← symlinks: NVIDIA
├── collections/<Set>/               ← symlinks + study material: VLA_RL, VLAStudy
├── index.json                       ← generated catalogue (read by paper-map)
└── scripts/shelf.py                 ← add · move · link · index · check
```

The symlinks in `domains/`, `orgs/` and `collections/`, and `index.json`, are **generated** — don't
edit them by hand. `README.md` files and other regular files in those folders (annotated indexes,
slides) are hand-written and left alone by the tooling.

## paper.yaml

```yaml
id: arxiv:2406.09246
title: 'OpenVLA: An Open-Source Vision-Language-Action Model'
venue: CoRL
year: 2024
domains: [VLA]
links:
  arxiv: https://arxiv.org/abs/2406.09246
  pdf: https://arxiv.org/pdf/2406.09246
edges:
  - to: RT-2
    says: Reproduces RT-2's recipe, a pretrained VLM that emits robot actions as text tokens, as an open 7B model.
```

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Stable key that survives moves: `arxiv:<id>`, else `openreview:<id>`, else `slug:<folder>` |
| `title` | yes | Full paper title |
| `short` | | Name used in the map and in edges. Defaults to the title before `:` (`OpenVLA`); set it when a paper is known by another name (`OpenVLA-OFT`) |
| `venue`, `year` | yes | `ICML`, `CoRL`, `RSS`, `ICRA`, `ICLR`, `CVPR`, `RA-L`, … or `arXiv`. Must match the folder (`papers/CoRL2024/`) |
| `track` | | `oral`, `spotlight` or `poster` |
| `domains` | | Topics → `domains/<name>/` |
| `orgs` | | Lead organizations → `orgs/<name>/` |
| `collections` | | Study sets / reading lists → `collections/<name>/` |
| `tags` | | Finer labels (e.g. `memory`, `hierarchical`); no folders, but paper-map shows them |
| `pdf_available` | | `false` when no public preprint exists yet |
| `links` | | `arxiv`, `pdf`, `openreview`, `icml`, `project`, `code`, `blog`, … |
| `edges` | | Connections from this paper to others — see below |
| `notes` | | Free text, e.g. the original venue line when it carried extra detail |

## Edges

An edge is the most atomic connection between two papers: **one sentence, one claim**, written by
a person or an agent. Edges are what [paper-map](https://github.com/acensia/paper-map) draws; domains
and tags only color and filter.

- An edge lives in the `paper.yaml` of the paper the sentence is about and points `to` another paper.
  Read it as *"this paper → `to`: `says`"*.
- `to` can be the short name (`RT-2`), the title, the folder name or the id. Case and punctuation don't
  matter, and `check` fails if it doesn't match exactly one paper — so edges survive moves and renames.
- Two different relations between the same pair are two edges.
- `by` records who wrote it when that wasn't you, e.g. `by: claude`. paper-map draws those dashed
  until you've reviewed them (delete the `by` line to confirm one).

## Everyday use

```sh
pip install pyyaml                                          # the only dependency

python3 scripts/shelf.py edge OpenVLA RT-2 "Reproduces RT-2's recipe as an open 7B model."
python3 scripts/shelf.py edge OpenVLA RT-2 "…" --by claude  # an agent records itself as the author

python3 scripts/shelf.py add 2501.01234 --domains VLA --pdf # new preprint: title from arXiv, year from the id
python3 scripts/shelf.py add 2501.01234 --venue CoRL --year 2025 --domains VLA   # already accepted
python3 scripts/shelf.py move 2501.01234 CoRL 2025 --track oral                 # preprint got accepted

python3 scripts/shelf.py link     # after editing domains/orgs/collections in a paper.yaml by hand
python3 scripts/shelf.py index    # after editing any paper.yaml by hand
python3 scripts/shelf.py check    # validate everything; also runs in CI on every push and PR
```

`edge`, `add` and `move` refresh the links and `index.json` themselves; commit everything they change.
`move` keeps the folder name, uses `git mv`, and the gitignored PDF travels with the folder.

## Conventions

- **One folder per paper**, named after the title (`: ` → `_-_`, spaces → `_`). Folder names are
  unique across the shelf, because every view is flat.
- **One home per paper.** To show a paper in more places, add a domain/org/collection — never copy it.
- **ICML Orals and Spotlights** share the venue folder; the track lives in `paper.yaml`. ICML's
  topic categories (LLM_Reasoning, Robotics, …) became domains.
- **Annotated indexes** live next to their links: `domains/VLA/README.md`, `orgs/NVIDIA/README.md`,
  `papers/ICML2026/README.md`, …
- **Symlinks** work on Linux, macOS and WSL. A native Windows clone needs Developer Mode and
  `git config core.symlinks true`.

## PDFs

PDFs are **gitignored** — about 1.2 GB if everything is downloaded. They are author preprints,
re-downloadable from `links.pdf` in each `paper.yaml` (or fetched by `shelf.py add --pdf`). This may
move to [Git LFS](https://git-lfs.com/) later: `git lfs track "*.pdf"`, drop `*.pdf` from
`.gitignore`, commit.

## History

- `LongHorizon` ([long-horizon-papers](https://github.com/acensia/long-horizon-papers)) and
  `VLAStudy` ([vla-study](https://github.com/acensia/vla-study)) were submodules until Dec 2026, when
  they were merged in with full history (`git subtree`).
- The venue layout was produced by a one-off script, `scripts/migrate_layout.py`, kept in commit
  `95d08c6` and removed afterwards.
