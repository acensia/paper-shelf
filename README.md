# long-horizon-papers

A curated collection of **2026 papers on long-horizon tasks**, spanning LLM agents,
vision-language models (VLM), and vision-language-action models (VLA).
Used as a submodule of [paper-shelf](https://github.com/acensia/paper-shelf);
follows the same conventions (one folder per paper, `source.txt` metadata, PDFs gitignored).

## LLM — long-horizon agents

| Date | Paper | arXiv |
|------|-------|-------|
| Jun 2026 | Agent Memory: Characterization and System Implications of Stateful Long-Horizon Workloads — first systems-level characterization of agent memory, with a taxonomy along four axes | [2606.06448](https://arxiv.org/abs/2606.06448) |
| May 2026 | Meta-Cognitive Memory Policy Optimization for Long-Horizon LLM Agents — "Belief Entropy" probes how uncertain the model is about latent task state given its compressed memory | [2605.30159](https://arxiv.org/abs/2605.30159) |
| Apr 2026 | Rethinking Agentic Reinforcement Learning in Large Language Models — RL for agentic LLMs with focus on long-horizon planning and tool use | [2604.27859](https://arxiv.org/abs/2604.27859) |
| Apr 2026 | YC-Bench: Benchmarking AI Agents for Long-Term Planning and Consistent Execution — agent runs a simulated startup over a one-year horizon, hundreds of turns | [2604.01212](https://arxiv.org/abs/2604.01212) |
| Mar 2026 | Beyond pass@1: A Reliability Science Framework for Long-Horizon LLM Agents — reliability-focused evaluation methodology | [2603.29231](https://arxiv.org/abs/2603.29231) |
| Mar 2026 | The Y-Combinator for LLMs: Solving Long-Context Rot with Lambda-Calculus — tackles context degradation over long executions | [2603.20105](https://arxiv.org/abs/2603.20105) |
| Mar 2026 | A Subgoal-driven Framework for Improving Long-Horizon LLM Agents — online subgoal decomposition + MiRA, RL with milestone-based dense rewards | [2603.19685](https://arxiv.org/abs/2603.19685) |
| Mar 2026 | Memex(RL): Scaling Long-Horizon LLM Agents via Indexed Experience Memory — indexed experience memory for workflows spanning hundreds of steps | [2603.04257](https://arxiv.org/abs/2603.04257) |
| Feb 2026 | KLong: Training LLM Agent for Extremely Long-horizon Tasks — **withdrawn by author (Apr 2026)** due to data errors | [2602.17547](https://arxiv.org/abs/2602.17547) |
| Feb 2026 | AgentLAB: Benchmarking LLM Agents against Long-Horizon Attacks — security angle: adaptive multi-turn attacks | [2602.16901](https://arxiv.org/abs/2602.16901) |
| Jan 2026 | Continuum Memory Architectures for Long-Horizon LLM Agents — memory for long-running workflows | [2601.09913](https://arxiv.org/abs/2601.09913) |
| Jan 2026 | InfiAgent: An Infinite-Horizon Framework for General-Purpose Autonomous Agents | [2601.03204](https://arxiv.org/abs/2601.03204) |

## VLM — long-horizon planning

| Date | Paper | arXiv |
|------|-------|-------|
| Apr 2026 | Goal2Skill: Long-Horizon Manipulation with Adaptive Planning and Reflection — VLM high-level planner with reflective replanning, separated from visuomotor execution | [2604.13942](https://arxiv.org/abs/2604.13942) |
| Mar 2026 | AgentVLN: Towards Agentic Vision-and-Language Navigation — agentic VLN over extended horizons | [2603.17670](https://arxiv.org/abs/2603.17670) |
| Mar 2026 | Recurrent Reasoning with Vision-Language Models for Estimating Long-Horizon Embodied Task Progress — progress estimation as the key signal for multi-step execution | [2603.17312](https://arxiv.org/abs/2603.17312) |

## VLA — long-horizon manipulation

| Date | Paper | arXiv |
|------|-------|-------|
| May 2026 | Towards Long-horizon Embodied Agents with Tool-Aligned Vision-Language-Action Models — "VLAs-as-tools": a planning VLM invokes bounded VLA executions as physical tools | [2605.13119](https://arxiv.org/abs/2605.13119) |
| Mar 2026 | Non-Markovian Long-Horizon Robot Manipulation via Keyframe Chaining — links key historical frames to model long-horizon dependencies | [2603.01465](https://arxiv.org/abs/2603.01465) |
| Feb 2026 | LiLo-VLA: Compositional Long-Horizon Manipulation via Linked Object-Centric Policies — modular, zero-shot generalization to novel long-horizon tasks | [2602.21531](https://arxiv.org/abs/2602.21531) |
| Feb 2026 | Recursive Belief Vision Language Action Models | [2602.20659](https://arxiv.org/abs/2602.20659) |
| Feb 2026 | BagelVLA: Enhancing Long-Horizon Manipulation via Interleaved Vision-Language-Action Generation — interleaves textual reasoning + visual forecasting into the action loop | [2602.09849](https://arxiv.org/abs/2602.09849) |
| Feb 2026 | Efficient Long-Horizon Vision-Language-Action Models via Static-Dynamic Disentanglement — splits visual tokens into static/dynamic to cut context length over long episodes | [2602.03983](https://arxiv.org/abs/2602.03983) |
| Jan 2026 | PALM: Progress-Aware Policy Learning via Affordance Reasoning for Long-Horizon Robotic Manipulation — SOTA on CALVIN and LIBERO-LONG | [2601.07060](https://arxiv.org/abs/2601.07060) |

## Trends (as of Jun 2026)

- **LLM side**: shift from prompting/planning tricks to **memory systems** (indexed experience,
  continuum/meta-cognitive memory) and **RL with dense milestone rewards**.
- **VLA side**: convergence on **hierarchy** — a VLM planner orchestrating bounded low-level
  policies — plus context-efficiency tricks (keyframe chaining, static/dynamic token
  disentanglement) to survive long episodes.

22 papers total · 21 with PDFs · 1 withdrawn (KLong).

PDFs are gitignored (same policy as paper-shelf); re-download via the `PDF:` link in each `source.txt`.
