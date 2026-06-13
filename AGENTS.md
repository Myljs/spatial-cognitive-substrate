# AGENTS.md — AI Agent Behavior Guide

> This file instructs AI coding agents (Codex, Claude Code, Cursor, etc.) how to work with this repository. Last updated: 2026-06-12.

## Project Overview

Spatial Cognitive Substrate is a self-improving multi-agent framework. It solves two problems:
1. **Spatial reasoning** for LLMs (converting natural language to geometry)
2. **Evolutionary self-improvement** (agents optimizing themselves)

## Repository Structure

```
src/             → Core code. Edit here for algorithm changes.
  spatial_primitives.py  → Geometry engine. Pure Python + shapely.
  evolution_engine.py    → Self-improvement loop. The main framework.
  api_cache.py           → API response caching layer.
docs/            → Theory and architecture. Read before making design changes.
experiments/     → Experiment configs and archived results.
skills/          → Agent skill definitions following SKILL.md format.
```

## Build & Test

```bash
# Run all tests
python -m pytest tests/

# Run single module test
python src/spatial_primitives.py

# Run evolution engine (dry-run)
python src/evolution_engine.py --experiment experiments/config.yaml --dry-run
```

## Code Conventions

- **Python 3.12+** — standard library preferred, minimal external dependencies
- **shapely** for geometry — not hand-rolled math
- **No GPU required** — all computation is CPU-based or API-call-based
- **YAML for config** — `experiments/config.yaml` defines experiment parameters
- **JSONL for archives** — `archive.jsonl` append-only, grep-able

## What NOT to Modify

- `experiments/archive.jsonl` — historical experiment data (read-only)
- `docs/*` — documentation structure (content can be updated)
- `AGENTS.md` — this file (agent behavior guide)

## Testing Requirements

- Every new geometry function must include an `if __name__ == "__main__"` test block
- Evolution engine changes must pass a `--dry-run` before live execution
- API cache changes must pass the built-in self-test
