# NVIDIA — Research Papers

Papers where **NVIDIA** is the lead affiliation, weighted toward the shelf's existing interests:
robotics, embodied AI, and foundation models. Affiliations were checked per paper — not assumed
from the model name.

Same conventions as the rest of the shelf: one folder per paper, `source.txt` metadata, PDFs gitignored.

## The three stacks

**GEAR (embodied agents).** NVIDIA's robot-learning group, and the thread that connects most of
this list. It runs on the premise that *data*, not architecture, is the bottleneck: *MimicGen* and
*DexMimicGen* synthesize thousands of manipulation demos from a handful of human ones; *EgoScale*
pushes the same idea to 20k hours of action-labeled egocentric human video and reports a scaling
law. *Eureka* attacks the other data bottleneck — reward functions — by having an LLM write and
evolve reward code (this is the pen-spinning one). Downstream of all that: *GR00T N1*, the open
humanoid VLA foundation model, plus *HOVER* for whole-body humanoid control, and *ENPIRE* (2026),
which closes the loop by letting coding agents run real-hardware experiments on themselves.

**Cosmos (world foundation models).** The bet that a video model with physical common sense is the
right substrate for robotics. *Cosmos WFM Platform* opened the tokenizers and diffusion/AR models;
*Cosmos-Reason1* bolted on embodied reasoning; *Predict2.5/Transfer2.5* unified the generation
paths for sim-to-real; *Cosmos 3* (2026) folds language, image, video, audio, and action into a
single mixture-of-transformers world model. *DreamGen* and *DreamZero* are where the two stacks
meet — using a video world model to synthesize robot trajectories, or to *be* the policy zero-shot.

**Infra & perception.** *Megatron-LM* is the outlier by date (2019) but is why the rest is
possible: tensor model parallelism made billion-parameter transformer training practical.
*Isaac Lab* is the GPU-parallel simulator underneath the robotics work. *FoundationPose*
(6D pose for unseen objects), *Describe Anything* (localized captioning), and *Llama-Nemotron*
(open reasoning LLMs) round it out.

## Papers

Sorted newest-first.

| Date | Paper | Team | arXiv |
|------|-------|------|-------|
| Jun 2026 | **ENPIRE** — coding agents run a closed real-hardware research loop; 99% pass@8 on contact-rich tasks | GEAR | [2606.19980](https://arxiv.org/abs/2606.19980) |
| Jun 2026 | **Cosmos 3** — mixture-of-transformers unifying language, image, video, audio, and action into one world model | Cosmos | [2606.02800](https://arxiv.org/abs/2606.02800) |
| Feb 2026 | **EgoScale** — 20k hours of action-labeled egocentric human video; a scaling law for dexterous manipulation pretraining | GEAR | [2602.16710](https://arxiv.org/abs/2602.16710) |
| Feb 2026 | **DreamZero** (World Action Models are Zero-shot Policies) — 14B video-diffusion world model jointly predicting video and actions | GEAR | [2602.15922](https://arxiv.org/abs/2602.15922) |
| Nov 2025 | **Isaac Lab** — the canonical paper for NVIDIA's GPU-parallel robot learning simulator; successor to Isaac Gym/Orbit | Isaac / Omniverse | [2511.04831](https://arxiv.org/abs/2511.04831) |
| Nov 2025 | **Cosmos-Predict2.5 / Transfer2.5** — unified Text/Image/Video2World generation and sim-to-real transfer | Cosmos | [2511.00062](https://arxiv.org/abs/2511.00062) |
| May 2025 | **DreamGen** — video world models synthesize neural trajectories, giving robot policies new verbs and environments | GEAR | [2505.12705](https://arxiv.org/abs/2505.12705) |
| May 2025 | **Llama-Nemotron** — open reasoning LLM family with toggleable reasoning and NAS-optimized inference efficiency | ADLR / Nemotron | [2505.00949](https://arxiv.org/abs/2505.00949) |
| Apr 2025 | **Describe Anything** — region-level detailed captioning model, data pipeline, and the DLC-Bench benchmark | NVIDIA Research | [2504.16072](https://arxiv.org/abs/2504.16072) |
| Mar 2025 | **Cosmos-Reason1** — multimodal LLM giving world models physical common sense and embodied decision reasoning | Cosmos | [2503.15558](https://arxiv.org/abs/2503.15558) |
| Mar 2025 | **GR00T N1** — first open humanoid VLA foundation model; dual-system vision-language + diffusion action transformer | GEAR | [2503.14734](https://arxiv.org/abs/2503.14734) |
| Jan 2025 | **Cosmos World Foundation Model Platform** — open WFM platform: tokenizers, data curation, diffusion and autoregressive models | Cosmos | [2501.03575](https://arxiv.org/abs/2501.03575) |
| Oct 2024 | **DexMimicGen** — scales a handful of human demos into thousands of bimanual dexterous demonstrations automatically | GEAR / Seattle Robotics | [2410.24185](https://arxiv.org/abs/2410.24185) |
| Oct 2024 | **HOVER** — unified whole-body humanoid controller distilled from motion imitation, spanning multiple control modes | GEAR | [2410.21229](https://arxiv.org/abs/2410.21229) |
| Dec 2023 | **FoundationPose** — one model for model-based *and* model-free 6D pose estimation and tracking of unseen objects | Seattle Robotics | [2312.08344](https://arxiv.org/abs/2312.08344) |
| Oct 2023 | **MimicGen** — autonomously synthesizes large manipulation datasets from few human demos via trajectory adaptation | Seattle Robotics | [2310.17596](https://arxiv.org/abs/2310.17596) |
| Oct 2023 | **Eureka** — LLMs write and evolve reward code, reaching human-level RL reward design (incl. dexterous pen spinning) | GEAR | [2310.12931](https://arxiv.org/abs/2310.12931) |
| Sep 2019 | **Megatron-LM** — tensor model parallelism that made billion-plus-parameter transformer training practical | ADLR | [1909.08053](https://arxiv.org/abs/1909.08053) |

18 papers · all with PDFs.

**Deliberately excluded:** GR00T N1.5 / N1.6 (no standalone arXiv paper — blog and HuggingFace card
only) and VoxPoser (Stanford-led, not NVIDIA).

**Elsewhere on the shelf:** GR00T N1 is also a landmark VLA; the broader VLA lineage lives in
[`VLA/`](../VLA).

PDFs are gitignored (same policy as the rest of paper-shelf); re-download via the `PDF:` link in each `source.txt`.
