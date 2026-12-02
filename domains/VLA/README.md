# VLA — Vision-Language-Action Models

The canonical line of work on **vision-language-action models**: policies that take pixels and a
language instruction and emit robot actions. This is the *foundations* shelf — the papers that
defined the field and the open baselines everyone benchmarks against.

For long-horizon-specific VLA work (memory, hierarchical planners, world-model subgoals), see
[`domains/LongHorizon/`](../LongHorizon). For NVIDIA's embodied stack (GR00T, Cosmos, Eureka), see
[`orgs/NVIDIA/`](../../orgs/NVIDIA).

This folder links every paper tagged `VLA`, including the long-horizon VLA work; the annotated
table below covers the foundations subset. Papers live in `papers/<Venue><Year>/` with a `paper.yaml`.

## The lineage

**Precursor.** *Diffusion Policy* (2023) isn't a VLA — no language, no VLM — but its
denoising-diffusion action head with action chunking became the action decoder that most later
VLAs bolt onto a VLM backbone. Worth reading first.

**The founding trio.** *RT-1* tokenized actions and showed multi-task real-robot imitation scales.
*RT-2* coined the term VLA: co-finetune a web-scale VLM with actions emitted as text tokens, and
web semantics transfer to the robot. *Open X-Embodiment / RT-X* pooled 22 embodiments into the
dataset that everything since pretrains on.

**The open baselines.** *Octo* and *OpenVLA* made the recipe reproducible; OpenVLA (7B, on OX-E)
is the de facto thing to beat. *OpenVLA-OFT* later showed the decoding scheme — parallel decode,
action chunking, L1 regression instead of autoregressive tokens — was worth 26× throughput.

**The action-representation fork.** The open question is how to emit actions.
Autoregressive text tokens (RT-2) are slow and quantized; *FAST* fixes the tokenizer with a DCT
frequency-space code, while *π₀*, *RDT-1B*, *CogACT*, and *TinyVLA* instead attach a continuous
flow-matching or diffusion expert to the VLM. π₀ hitting 50 Hz dexterous control is the reference
point for that branch.

**Scaling out.** *π₀.₅* (open-world generalization to unseen homes), *Gemini Robotics* and
*1.5* (motion transfer across embodiments, explicit embodied reasoning before acting),
*WALL-OSS* and *AgiBot GO-1* (open embodied foundation models at dataset scale),
*SpatialVLA* (3D spatial encoding for cross-embodiment transfer).

## Papers

Sorted newest-first.

| Date | Paper | Venue | arXiv |
|------|-------|-------|-------|
| Oct 2025 | **Gemini Robotics 1.5** — multi-embodiment VLA with motion transfer + interleaved embodied reasoning before acting | arXiv | [2510.03342](https://arxiv.org/abs/2510.03342) |
| Sep 2025 | **WALL-OSS** (Igniting VLMs toward the Embodied Space) — open-source embodied foundation model unifying cross-level CoT reasoning and action synthesis | arXiv | [2509.11766](https://arxiv.org/abs/2509.11766) |
| Apr 2025 | **π₀.₅** — heterogeneous co-training with high-level subtask prediction; generalizes to entirely unseen homes | arXiv | [2504.16054](https://arxiv.org/abs/2504.16054) |
| Mar 2025 | **Gemini Robotics** — Gemini-2.0-based generalist VLA family with strong embodied reasoning and dexterity | arXiv | [2503.20020](https://arxiv.org/abs/2503.20020) |
| Mar 2025 | **AgiBot World Colosseo / GO-1** — million-trajectory dataset plus a generalist policy using latent action representations | arXiv | [2503.06669](https://arxiv.org/abs/2503.06669) |
| Feb 2025 | **OpenVLA-OFT** (Fine-Tuning VLA Models) — parallel decoding, action chunking, L1 regression; 26× throughput, 97% success | arXiv | [2502.19645](https://arxiv.org/abs/2502.19645) |
| Jan 2025 | **SpatialVLA** — Ego3D position encoding + adaptive action grids for cross-embodiment spatial generalization | RSS 2025 | [2501.15830](https://arxiv.org/abs/2501.15830) |
| Jan 2025 | **FAST** — DCT-based frequency-space action tokenizer; makes autoregressive VLAs viable at high-frequency dexterous control | arXiv | [2501.09747](https://arxiv.org/abs/2501.09747) |
| Nov 2024 | **CogACT** — componentized VLM cognition module plus a dedicated diffusion-transformer action module | arXiv | [2411.19650](https://arxiv.org/abs/2411.19650) |
| Oct 2024 | **π₀** — flow-matching action expert on a VLM backbone; 50 Hz dexterous control across many robots | arXiv | [2410.24164](https://arxiv.org/abs/2410.24164) |
| Oct 2024 | **RDT-1B** — 1.2B diffusion transformer with a unified action space, pretrained on 46 multi-robot datasets | ICLR 2025 | [2410.07864](https://arxiv.org/abs/2410.07864) |
| Sep 2024 | **TinyVLA** — compact multimodal backbone with a diffusion head; fast inference without robot pretraining data | RA-L 2025 | [2409.12514](https://arxiv.org/abs/2409.12514) |
| Jun 2024 | **OpenVLA** — 7B open VLA on Open X-Embodiment; the de facto open baseline, efficient LoRA fine-tuning | CoRL 2024 | [2406.09246](https://arxiv.org/abs/2406.09246) |
| May 2024 | **Octo** — open transformer diffusion policy on 800k trajectories, flexibly finetuned to new sensors/actions | RSS 2024 | [2405.12213](https://arxiv.org/abs/2405.12213) |
| Nov 2023 | **RoboFlamingo** (VL Foundation Models as Effective Robot Imitators) — adapts OpenFlamingo with a policy head for language-conditioned manipulation | ICLR 2024 | [2311.01378](https://arxiv.org/abs/2311.01378) |
| Oct 2023 | **Open X-Embodiment / RT-X** — pooled 22-embodiment dataset showing positive cross-robot transfer; the standard pretraining corpus | ICRA 2024 | [2310.08864](https://arxiv.org/abs/2310.08864) |
| Jul 2023 | **RT-2** — coined "VLA": co-finetune a web-scale VLM with actions as text tokens, for semantic generalization | CoRL 2023 | [2307.15818](https://arxiv.org/abs/2307.15818) |
| Mar 2023 | **Diffusion Policy** — denoising-diffusion visuomotor policies with action chunking; the action head most VLAs reuse | RSS 2023 | [2303.04137](https://arxiv.org/abs/2303.04137) |
| Dec 2022 | **RT-1** — tokenized-action transformer on 130k demos; established scalable multi-task real-robot imitation | RSS 2023 | [2212.06817](https://arxiv.org/abs/2212.06817) |

19 papers · all with PDFs.

**Also linked here:** *GR00T N1*, NVIDIA's open humanoid VLA foundation model, annotated in
[`orgs/NVIDIA/`](../../orgs/NVIDIA).

PDFs are gitignored; re-download via `links.pdf` in each paper's `paper.yaml`.
