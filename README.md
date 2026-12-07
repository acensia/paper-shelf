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
├── orgs/<Org>/                      ← symlinks: NVIDIA, Robbyant
├── collections/<Set>/               ← symlinks + study material: VLA_RL, VLAStudy, WAM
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
```

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Stable key that survives moves: `arxiv:<id>`, else `openreview:<id>`, else `slug:<folder>` |
| `title` | yes | Full paper title |
| `venue`, `year` | yes | `ICML`, `CoRL`, `RSS`, `ICRA`, `ICLR`, `CVPR`, `RA-L`, … or `arXiv`. Must match the folder (`papers/CoRL2024/`) |
| `track` | | `oral`, `spotlight` or `poster` |
| `domains` | | Topics → `domains/<name>/` |
| `orgs` | | Lead organizations → `orgs/<name>/` |
| `collections` | | Study sets / reading lists → `collections/<name>/` |
| `tags` | | Finer labels (e.g. `memory`, `hierarchical`); no folders, but paper-map shows them |
| `pdf_available` | | `false` when no public preprint exists yet |
| `links` | | `arxiv`, `pdf`, `openreview`, `icml`, `project`, `code`, `blog`, … |
| `notes` | | Free text, e.g. the original venue line when it carried extra detail |

## Everyday use

```sh
pip install pyyaml                                          # the only dependency

python3 scripts/shelf.py add 2501.01234 --domains VLA --pdf # new preprint: title from arXiv, year from the id
python3 scripts/shelf.py add 2501.01234 --venue CoRL --year 2025 --domains VLA   # already accepted
python3 scripts/shelf.py move 2501.01234 CoRL 2025 --track oral                 # preprint got accepted

python3 scripts/shelf.py link     # after editing domains/orgs/collections in a paper.yaml by hand
python3 scripts/shelf.py index    # after editing any paper.yaml by hand
python3 scripts/shelf.py check    # validate everything; also runs in CI on every push and PR
```

`add` and `move` refresh the links and `index.json` themselves; commit everything they change.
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
