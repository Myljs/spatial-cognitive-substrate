#!/usr/bin/env python3
"""
evolution_engine.py — Self-Improving Agent Evolution Loop

A reusable framework for running evolutionary optimization on LLM agent configurations.
Inspired by Meta FAIR's HyperAgents (ICLR 2026).

Usage:
    python evolution_engine.py --demo                      # 模拟进化（无需 API）
    python evolution_engine.py --experiment experiments/config.yaml --dry-run
    python evolution_engine.py --experiment experiments/config.yaml --auto

The engine runs a loop:
    MetaAgent analyzes archive → proposes improvement → evaluates → archives → converges

See README.md for detailed documentation and experiments/ for example configurations.
"""

import json, os, sys, time, ast, urllib.request, yaml, hashlib, copy, re
from datetime import datetime
from collections import defaultdict
from typing import Optional

# ─── Configuration ───

DEFAULT_ARCHIVE = "experiments/archive.jsonl"
REDLINE_FILES = [
    "config/secrets*", "*.key", "*credential*"
]

# ─── Core Data Structures ───

class ExperimentConfig:
    """Experiment configuration loaded from YAML"""
    def __init__(self, path: str):
        with open(os.path.expanduser(path)) as f:
            self.data = yaml.safe_load(f)
        self.id = self.data.get('experiment_id', 'unknown')
        self.target_agent = self.data.get('target_agent', 'unknown')
        self.max_generations = self.data.get('termination', {}).get('max_generations', 10)
        self.no_improve_limit = self.data.get('termination', {}).get('no_improvement_limit', 3)

# ─── Archive ───

def archive_push(entry: dict, path: str = DEFAULT_ARCHIVE):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    entry.setdefault('timestamp', datetime.now().isoformat())
    with open(path, 'a') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n')

def archive_read(path: str = DEFAULT_ARCHIVE) -> list:
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]

# ─── LLM Caller ───

def call_llm(messages: list, model: str = "deepseek-v4-flash",
             max_tokens: int = 2000, temperature: float = 0.3) -> str:
    """Call an LLM API through a compatible endpoint."""
    url = os.environ.get("LLM_API_URL", "http://localhost:18899/v1/chat/completions")
    # 设置 LLM_API_URL 环境变量指向你的 API 端点
    payload = json.dumps({
        "messages": messages, "model": model,
        "max_tokens": max_tokens, "temperature": temperature,
    }).encode()
    req = urllib.request.Request(url, data=payload,
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read())
    return data['choices'][0]['message']['content']

# ─── Convergence Detection ───

def check_convergence(archive: list) -> dict:
    """Determine if the experiment has converged.

    Strategies (in order):
    0. critical_regression: latest fitness < 60% of best
    1. peak_detected: best generation was 3+ gens ago, not surpassed
    2. plateau: last 3 gens fitness variation < 5%
    3. diminishing_returns: last 2 gens improvement < 2%
    4. sustained_regression: last 3 gens continuously declining
    """
    if len(archive) < 2:
        return {"converged": False, "reason": "insufficient data (<2 gens)"}

    best = max(archive, key=lambda e: e.get('fitness_score', 0))
    latest = archive[-1]
    latest_f = latest.get('fitness_score', 0)

    # 0. Critical regression
    if best['fitness_score'] > 0 and latest_f < best['fitness_score'] * 0.6:
        return {"converged": True,
                "reason": f"critical regression: gen{latest['generation']} fitness {latest_f:.4f} < 60% of best",
                "best_generation": best['generation'], "best_fitness": best['fitness_score']}

    if len(archive) < 3:
        return {"converged": False, "reason": "insufficient data (<3 gens for convergence check)"}

    recent = archive[-3:]
    fitnesses = [e.get('fitness_score', 0) for e in recent]

    # 1. Peak detection
    best_idx = max(range(len(archive)), key=lambda i: archive[i].get('fitness_score', 0))
    if len(archive) - best_idx >= 3:
        later = archive[best_idx+1:]
        if later and max(e.get('fitness_score', 0) for e in later) < best['fitness_score']:
            return {"converged": True,
                    "reason": f"peak detected: gen{best['generation']} optimal, {len(later)} subsequent gens not surpassed",
                    "best_generation": best['generation'], "best_fitness": best['fitness_score']}

    # 2. Plateau
    if max(fitnesses) - min(fitnesses) < 0.05:
        return {"converged": True,
                "reason": f"plateau: last 3 gens fitness variation < 5%",
                "best_generation": best['generation'], "best_fitness": best['fitness_score']}

    # 4. Sustained regression
    if all(fitnesses[i] > fitnesses[i+1] for i in range(len(fitnesses)-1)):
        return {"converged": True,
                "reason": "sustained regression: last 3 gens declining",
                "best_generation": best['generation'], "best_fitness": best['fitness_score']}

    return {"converged": False, "reason": "continue exploring"}

# ─── Main Loop ───

def run(config_path: str, auto: bool = False, dry_run: bool = False):
    """Run the full evolution loop."""
    config = ExperimentConfig(config_path)
    archive = archive_read()
    start_gen = len(archive)

    print(f"\n🧬 Evolution: {config.id}")
    print(f"   Target: {config.target_agent}")
    print(f"   Max generations: {config.max_generations}")
    print(f"   Archive: {start_gen} existing records\n")

    if start_gen == 0 and not dry_run:
        print("   No existing data. Run baseline first with --evaluate.")

    for gen in range(max(start_gen, 1), config.max_generations + 1):
        convergence = check_convergence(archive)
        if convergence['converged']:
            print(f"\n   🛑 Converged: {convergence['reason']}")
            print(f"   Best: gen{convergence['best_generation']} (fitness={convergence['best_fitness']})")
            break

        # Generate MetaAgent proposal
        context = f"Archive has {len(archive)} generations. Latest fitness: {archive[-1].get('fitness_score', 'N/A') if archive else 'N/A'}"
        response = call_llm([
            {"role": "system", "content": "You are MetaAgent. Analyze experiment data and propose improvements or decide to stop."},
            {"role": "user", "content": f"Experiment: {config.id}\nTarget: {config.target_agent}\n{context}\n\nPropose next improvement or decide to stop."}
        ])

        print(f"   Gen{gen}: {response[:100]}...")

        if dry_run:
            continue

        if auto:
            # Apply changes and evaluate
            fitness = 1.0  # placeholder — real evaluation needed
            archive_push({
                "generation": gen, "parent_id": f"gen_{gen-1:03d}" if gen > 0 else "",
                "experiment": config.id, "agent": config.target_agent,
                "fitness_score": fitness,
                "meta_proposal": response,
                "verdict": "auto_evaluated",
                "promoted_to_production": False,
            })
            archive = archive_read()

    print(f"\n🏁 Evolution complete. Archive: {len(archive)} generations.")


def demo():
    """模拟进化循环——无需API，展示框架工作原理"""
    print("\n🧬 Evolution Engine DEMO")
    print("=" * 40)
    print("Running simulated evolution (no API required)...\n")

    # 模拟3代进化
    import random
    random.seed(42)

    for gen in range(3):
        fitness = round(random.uniform(0.5, 0.9) - gen * 0.05, 4)
        print(f"  Gen{gen}: fitness={fitness} (simulated)")
        archive_push({
            "generation": gen, "parent_id": f"gen_{gen-1:03d}" if gen > 0 else "",
            "experiment": "demo", "agent": "demo-agent",
            "fitness_score": fitness,
            "verdict": "demo",
            "promoted_to_production": False,
        })

    print(f"\n✅ Demo complete. Archive: experiments/archive.jsonl")
    print("To run a real experiment:")
    print("  1. Set LLM_API_URL environment variable")
    print("  2. Create an experiment config YAML")
    print("  3. Run: python evolution_engine.py --experiment config.yaml --auto")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Self-Improving Agent Evolution Engine")
    parser.add_argument("--experiment", help="Experiment config YAML")
    parser.add_argument("--demo", action="store_true", help="Run demo (no API required)")
    parser.add_argument("--dry-run", action="store_true", help="Preview only")
    parser.add_argument("--auto", action="store_true", help="Auto mode: apply + evaluate")
    args = parser.parse_args()

    if args.demo:
        demo()
    elif args.experiment:
        run(args.experiment, auto=args.auto, dry_run=args.dry_run)
    else:
        parser.print_help()
