# WAM — World Action Models for Robotics

Study set for planning a WAM pretraining run: what the published models were initialized from, how
much data of which kind they used, and how they handle embodiments and task specification.

A **world action model** predicts future video and robot actions jointly, usually by fine-tuning a
pretrained video diffusion transformer. A VLA, by contrast, maps observations to actions without
modelling how the scene changes.

> **Provenance.** Everything here comes from web searches and paper fetches made on 2026-12-07 in a
> separate research session. The findings were gathered from preprints and vendor material (seven of the papers have since been confirmed as accepted — venues are marked in the tables); nothing is independently
> replicated. Confidence labels:
> **[V]** read in the paper text · **[S]** from an automated summary past a truncation point, or a
> search snippet · **[R]** from the code README · **[G]** general knowledge, not from this research.
> Re-check [S] numbers against the paper before quoting them.

## How the papers relate

```mermaid
graph LR
  subgraph Backbones
    Wan21[Wan2.1-I2V-14B]
    Wan22[Wan2.2-5B]
    CP2[Cosmos-Predict2 2B]
    CP25[Cosmos-Predict2.5]
  end
  subgraph Joint video+action denoising
    DreamZero
    LVA[LingBot-VA]
    VideoPolicy[Video Policy]
    JOPAT
  end
  subgraph Video backbone + action decoder
    mimic[mimic-video]
    DiT4DiT
    TAPESTRY
  end
  subgraph Latent-action world models
    DreamDojo
    LAWM
    BeingH[Being-H0.7]
    Rynn[RynnWorld-Latent]
  end
  Wan21 -->|init| DreamZero
  Wan22 -->|init| LVA
  CP2 -->|frozen backbone| mimic
  CP25 -->|init| DreamDojo
  LVA -->|successor, trained from scratch| LVA2[LingBot-VA 2.0]
  LVLA[LingBot-VLA] -->|successor| LVLA2[LingBot-VLA 2.0]
  LVLA -.same lab, VLA counterpart.- LVA
```

- **Backbone lineage.** DreamZero ← Wan2.1-I2V-14B-480P [S]; LingBot-VA ← Wan2.2-5B [V];
  mimic-video ← Cosmos-Predict2 2B, frozen [V]; DreamDojo ← Cosmos-Predict2.5 [V]. LingBot-VA 2.0
  breaks the pattern and trains from scratch [V].
- **Series.** LingBot-VA → LingBot-VA 2.0 (WAMs); LingBot-VLA → LingBot-VLA 2.0 (VLAs from the same
  lab, Robbyant — related but not WAMs).
- **Three families**, by where the action comes from — see the table.
- Backbone edges for Video Policy, JOPAT, DiT4DiT, TAPESTRY, LAWM, Being-H0.7 and RynnWorld-Latent
  are unknown: those papers were not opened.

## Papers

`tags` in each `paper.yaml` carry the family (`joint-denoising`, `action-decoder`, `latent-action`).

### Joint video+action denoising in one DiT
Needs action-labelled robot video; can co-train on action-free video with the video loss only.

| Paper | arXiv | Read? | Why it's here |
|---|---|---|---|
| [DreamZero](World_Action_Models_are_Zero-shot_Policies_DreamZero/) (NVIDIA) | [2602.15922](https://arxiv.org/abs/2602.15922) | partly | 14B model, ~500 h of one embodiment; diversity and backbone-size ablations. |
| [LingBot-VA](Causal_World_Modeling_for_Robot_Control_LingBot-VA/) (Robbyant, RSS 2026) | [2601.21998](https://arxiv.org/abs/2601.21998) | partly | ~16K h aggregated public robot data, unified 30-dim action vector, code + checkpoints. |
| [Video Policy](Video_Generators_are_Robot_Policies_Video_Policy/) | [2508.00795](https://arxiv.org/abs/2508.00795) | no | Snippet only. |
| [JOPAT](Point_Tracking_Improves_World_Action_Models_JOPAT/) (NeurIPS 2026) | [2605.23856](https://arxiv.org/abs/2605.23856) | no | Snippet only. |

### Video backbone + separate action decoder
The decoder acts as inverse dynamics on video features; needs very little action data.

| Paper | arXiv | Read? | Why it's here |
|---|---|---|---|
| [mimic-video](mimic-video_-_Video-Action_Models_for_Generalizable_Robot_Control_Beyond_VLAs/) (RSS 2026) | [2512.15692](https://arxiv.org/abs/2512.15692) | partly | Frozen backbone, decoders trained on ~2 h; claims 10x sample efficiency vs VLAs. |
| [DiT4DiT](DiT4DiT_-_Jointly_Modeling_Video_Dynamics_and_Actions_for_Generalizable_Robot_Control/) (NeurIPS 2026) | [2603.10448](https://arxiv.org/abs/2603.10448) | no | Snippet only. |
| [TAPESTRY](TAPESTRY_-_A_Single_Backbone_for_Video_Generation_and_Robot_Control/) (CoRL 2026) | [2610.36823](https://arxiv.org/abs/2610.36823) | no | Snippet only. |

### Latent-action world models
Latent actions inferred from frame pairs serve as proxy labels; unlocks unlabelled human video at
10k+ hour scale.

| Paper | arXiv | Read? | Why it's here |
|---|---|---|---|
| [DreamDojo](DreamDojo_A_Real-Time_Robot_World_Model_from_Large-Scale_Human_Videos/) (NVIDIA, ICML 2026 spotlight) | [2602.06949](https://arxiv.org/abs/2602.06949) | partly | 44k h human video; a simulator, not a policy; compute reported. |
| [LAWM](Latent_Action_Pretraining_Through_World_Modeling_LAWM/) | [2509.18428](https://arxiv.org/abs/2509.18428) | no | Snippet only. |
| [Being-H0.7](Being-H0.7_-_A_Latent_World-Action_Model_from_Egocentric_Videos/) (NeurIPS 2026) | [2605.00078](https://arxiv.org/abs/2605.00078) | no | Snippet only. |
| [RynnWorld-Latent](RynnWorld-Latent_-_A_Cross-Embodiment_World_Model_Conditioned_on_Universal_Latent_Actions/) | [2610.36791](https://arxiv.org/abs/2610.36791) | no | Human + teleop + sim relabelled into a shared latent-action space [S]. PDF too large to fetch. |

### Not assigned to a family

| Paper | arXiv | Read? | Why it's here |
|---|---|---|---|
| [LingBot-VA 2.0](Native_Video-Action_Pretraining_for_Generalizable_Robot_Control_LingBot-VA_2.0/) (Robbyant) | [2607.08639](https://arxiv.org/abs/2607.08639) | partly | From-scratch sparse-MoE WAM; demo-video prompting and a background planner. |
| [Open-HumanWAM](Open-HumanWAM_-_An_Open_Recipe_for_Scaling_Human_and_Robot_Experience_for_Embodied_Foundation_Models/) | [2611.06817](https://arxiv.org/abs/2611.06817) | no | 50,000 h egocentric human data with aligned action trajectories, human-only pretraining [S]. PDF too large to fetch. |
| [VAG](VAG_-_Dual-Stream_Video-Action_Generation_for_Embodied_Data_Synthesis/) | [2604.09330](https://arxiv.org/abs/2604.09330) | no | Snippet only. |

### Context

| Paper | arXiv | Why it's here |
|---|---|---|
| [Cosmos-Predict2.5](World_Simulation_with_Video_Foundation_Models_for_Physical_AI_Cosmos-Predict25/) | — | The backbone DreamDojo starts from; candidate backbone family. |
| [Do World Action Models Generalize Better than VLAs?](Do_World_Action_Models_Generalize_Better_than_VLAs_-_A_Robustness_Study/) | — | Already on the shelf; WAM-vs-VLA robustness. Not part of the 2026-12-07 research. |
| [LingBot-VLA](A_Pragmatic_VLA_Foundation_Model_LingBot-VLA/) | [2601.18692](https://arxiv.org/abs/2601.18692) | VLA, not a WAM. ~20,000 h real robot data, 9 dual-arm configurations. |
| [LingBot-VLA 2.0](From_Foundation_to_Application_-_Improving_VLA_Models_in_Practice_LingBot-VLA_2.0/) | [2607.06403](https://arxiv.org/abs/2607.06403) | VLA, not a WAM. 50,000 h robot + 10,000 h egocentric human. |
| [World Model for Robot Learning: A Comprehensive Survey](World_Model_for_Robot_Learning_-_A_Comprehensive_Survey/) | [2605.00080](https://arxiv.org/abs/2605.00080) | Survey. |
| [A Step Toward World Models](A_Step_Toward_World_Models_-_A_Survey_on_Robotic_Manipulation/) | [2511.02097](https://arxiv.org/abs/2511.02097) | Survey. |
| [A Comprehensive Survey on World Models for Embodied AI](A_Comprehensive_Survey_on_World_Models_for_Embodied_AI/) | [2510.16732](https://arxiv.org/abs/2510.16732) | Survey. |
| [Do World Models Make Better Robots?](Do_World_Models_Make_Better_Robots_A_Survey_of_Evaluation_Benchmarks_for_Predictive_Embodied_Intelligence/) | [2609.29669](https://arxiv.org/abs/2609.29669) | Survey of evaluation benchmarks. |

Also: [NVIDIA WAM glossary](https://www.nvidia.com/en-us/glossary/world-action-model/).

## Per-paper facts

### DreamZero
- 14B, initialized from Wan2.1-I2V-14B-480P [S]; "built upon a pretrained image-to-video diffusion
  backbone" [V]. ~7 Hz closed-loop [V], on 2 GB200 GPUs [S].
- Robot data: ~500 h AgiBot G1 teleop, 22 environments [V]; a separate model on DROID [S]. One model
  per embodiment; multi-embodiment "left for future work" [S].
- Diverse vs repetitive data at the same ~500 h: 50% vs 33% [S]. 14B vs 5B: 50% vs 21% [S].
- Post-training 12–40 h per task; new embodiment (YAM) with ~30 min play data [V, abstract].
  12–20 min of video-only data from another robot or a human raised unseen-task progress
  38.3% → ~55% [S].
- Actions: relative joint positions; multi-view frames concatenated; proprioception + one text
  instruction per chunk [S]. Pretraining 100K steps, batch 128; GPU count not reported [S].

### LingBot-VA
- Video stream initialized from Wan2.2-5B [V]; total 5.3B [S]; Wan2.2 causal video VAE.
- Robot data: ~16K hours, 1.4T tokens [S, but two later papers cite the same figure]. Datasets:
  AgiBot, RoboMind, InternData-A1 (sim), OXE (OpenVLA subset), UMI, RoboCOIN, internal [S]. No
  per-dataset hours, no embodiment count.
- Unified 30-dim dual-arm action vector (per arm 7 EEF + 7 joints + 1 gripper), missing dims
  zero-padded [R]. Frozen T5 text encoder, cross-attention [S].
- Post-training: 50 demos per real task; RoboTwin 2.0 2,500 clean + 25,000 randomized demos; LIBERO
  500 demos per suite [S]. Post-training runs on 8 GPUs [R]. Pretraining compute not stated.
- Released checkpoints: base, RoboTwin, LIBERO-Long (shared backbone) [R].
  Code: <https://github.com/robbyant/lingbot-va>.

### LingBot-VA 2.0
- Trained from scratch [V, abstract], sparse MoE video stream; ~15.3B total, ~2.5B active per token
  [S]. ViT autoencoder tokenizer with a frozen Perception Encoder teacher [V].
- Robot data: first-generation corpus plus "thousands of hours" of internal demonstrations; total
  not given [S]. Adds DROID via OXE. Human egocentric corpus "thousands of hours", ~65k episodes,
  600+ operators [S].
- Same 30-dim action space, quantile-normalized per dataset, missing dims masked; bimanual only,
  broader embodiments listed as future work [S].
- Task input: text via cross-attention to a frozen language model [V]; in-context learning from a
  human demo video (5,000+ tasks, 50,000+ samples) [S]; background planner at ~2 Hz using three
  keyframes + task goal [V].
- "adapts from only 10-15 demonstrations" [V]; real-world eval 20 demos per task, four tasks as one
  multi-task policy [S]. No 2.0 checkpoint released as of the README.
- **Inconsistency:** the 2.0 paper calls the first-generation corpus "thousands of hours", against
  the 16K hours cited elsewhere.

### DreamDojo
- Action-conditioned world model (a simulator), not a policy. Initialized from Cosmos-Predict2.5;
  2B and 14B variants [V].
- 44k hours of egocentric human video [V]: In-lab 55 h, EgoDex 829 h, DreamDojo-HV 43,827 h;
  sampling 1:2:10 [V].
- A 700M latent-action VAE gives proxy actions for all video [V]; robot data appears only in the
  latent-action model's mix. Text fixed to an empty prompt [V]. A target robot needs a
  reinitialized first action layer + full fine-tune.
- Compute: 256 H100s, 140k steps, batch 1024 [V]; post-training 128 H100s [S].

### mimic-video
- Frozen Cosmos-Predict2 2B backbone [V]; flow-matching action decoder reading intermediate video
  features. Backbone fine-tuned on a "200-hour corpus" [V]. Decoders trained on 1 h 33 m
  (512 episodes) and 2 h 14 m (480 episodes) [V]. Claims 10x sample efficiency vs VLAs [V, abstract].

## Datasets

Units differ between sources; treat as rough.

| Dataset | Size |
|---|---|
| Open X-Embodiment | 1M+ trajectories, ~20 embodiments |
| AgiBot World | ~1M trajectories, ~2,400 h in gripper subsets |
| DROID | 76k trajectories, ~350 h, 564 scenes (another source: ~95k / 500 h) |
| EgoDex | 829 h, 338k demos, 3D hand pose |
| Egocentric-10K | 10,000 h factory video, Apache 2.0 |

## Cross-cutting conclusions

**Robot data scale splits three ways:** aggregate public datasets to ~10K+ hours (LingBot-VA); a few
hundred hours of one embodiment with a large backbone (DreamZero); replace robot data with human
video (DreamDojo, Open-HumanWAM).

**Embodiment.** The video side is nearly embodiment-agnostic; the action side is where it bites.
Four strategies:

| Strategy | Used by | Caveat |
|---|---|---|
| One model per embodiment | DreamZero | |
| Unified padded action vector | LingBot-VA | arm + gripper only |
| Latent actions as a shared proxy | DreamDojo, RynnWorld-Latent, LAWM | still needs a per-robot action layer |
| Shared video backbone, per-robot action head | mimic-video | |

Adding a new robot afterwards is cheap by the authors' own numbers (30 min play data; 10–15 demos).

**Task specification.** Always a general interface, almost always language through the video
model's text conditioning; no task IDs or per-task heads. Precision on hard tasks comes from
post-training data. More general interfaces: demo video as prompt, and a planner (LingBot-VA 2.0).
[G] Video-model text encoders follow short literal instructions but reason poorly, so long-horizon
tasks usually pair the WAM with a VLM planner.

## Recommendation from the research session

Opinion, not a finding:

- Start from an open video backbone (Wan or Cosmos-Predict2).
- Share the video stream; keep action encoders/decoders per robot.
- Pretrain on well-known robots with public data; treat a less-known robot as an adaptation target
  (video-only in pretraining, a small teleop set for its action head).
- Condition on text through a generic cross-attention token slot, so demo-video or goal-image
  tokens can be added later.
- Label every episode with language, ideally at subtask level.

## Open gaps

- LingBot-VA: per-dataset hour breakdown, embodiment count and pretraining compute — not found.
- LingBot-VA 2.0: total robot hours — not found.
- Open-HumanWAM and RynnWorld-Latent PDFs exceeded the fetch size limit and were never read.
- Most DreamZero and DreamDojo ablation numbers are [S]; re-check against the papers.
- Nine papers are snippet-only (marked "no" under *Read?*); their family assignment comes from the
  snippets.

---
The paper links above are symlinks into `papers/<Venue><Year>/`; each folder holds `paper.yaml` plus the
untracked `<Title>__arXiv-<id>.pdf` (none downloaded yet — `links.pdf` in each `paper.yaml`).
