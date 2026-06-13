# Contributing to Spatial Cognitive Substrate

## How to contribute

1. **Fork** the repository
2. **Create an experiment branch**: `git checkout -b experiment/your-idea`
3. **Run the evolution loop**: `python src/evolution_engine.py --experiment experiments/config.yaml`
4. **Open a Pull Request** with your experiment data

## What makes a good contribution

- A new evaluation metric (evaluator strategy)
- A new parent selection strategy
- A new convergence detection rule
- Benchmark data on a new agent/task

## Guidelines

- Include experiment data in `experiments/archive.jsonl` format
- Keep AGENTS.md updated with any structural changes
- `--dry-run` before `--auto`
- No API keys or internal paths in commits
