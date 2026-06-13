# Spatial Cognitive Substrate

> **LLM 算不准坐标？让算法来算。想让它自己变好？进化循环来迭代。**
> This is an experiment platform. Every PR is an evolution experiment.

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)]()
[![Experiments Welcome](https://img.shields.io/badge/Experiments-Welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## 这是在做什么

LLM 可以说"把桌子放在窗户旁边"，但永远算不出坐标。
LLM 可以优化一段代码的参数，但不会自己决定"该停在这里了"。

**这套框架解决这两个问题：**

1. **声明式布局引擎** — LLM 出策略（"grid 3行2列间距2m"），算法算坐标。不需要 LLM 会几何，只需要它会选策略。
2. **自我改进进化循环** — Agent 自动分析自身表现、调参数、验证效果、收敛到最优。你不需要人工判断"这个参数好不好"。

---

> ⚠️ **Python 环境**：如果遇到 `PEP 668` 错误，请使用 `pip install -r requirements.txt --break-system-packages`，或先创建虚拟环境（`python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`）。

---

## 怎么参与

这不是一个"你下载来用"的工具。这是一个**实验平台**——你可以在自己的 Agent 上跑进化实验，每一次实验都在帮助这个框架变得更聪明。

**贡献一条实验记录：**

```bash
# 1. 跑声明式布局 demo（10 秒）
python layout_engine.py --strategy grid --cols 3 --rows 2 --width 40 --height 30

# 2. 在你的 Agent 上跑进化实验（需要 LLM API）
python evolution_engine.py --experiment experiments/config.yaml --auto

# 3. 提交你的实验结果
#    Fork → 添加你的 archive.jsonl → PR
```

**每条实验记录包含：**

```json
{"generation": 0, "agent": "codex", "fitness_score": 0.636, "config": "baseline"}
{"generation": 1, "agent": "codex", "fitness_score": 0.765, "config_diff": {"temperature": "1.0→0.3"}}
```

框架会自动和已有实验结果做对比，识别更好的配置。

---

## 当前实验成果

| Agent | 优化前 | 优化后 | 改进 | 发现者 |
|:------|:------:|:------:|:----:|:-------|
| 代码生成 (Codex) | 4719ms | **3920ms** | −17% | 内部 |
| 视觉分析 (Bailian) | 14992ms | **2121ms** | −86% | 内部 |
| SVG制图 (OpenClaw) | 80% viewBox | **100%** | +20% | 内部 |
| 空间布局 (Spatial) | 66.7% pass | **100%** | +33.3pp | 内部 |

**下一个实验可能来自你。** 如果你在自己的 Agent 上跑出了不一样的数据，提 PR。

---

## 项目结构

```
spatial-cognitive-substrate/
├── layout_engine.py          # 声明式布局核心（单文件，CLI+SVG）
├── src/evolution_engine.py   # 进化循环引擎（v0.2）
├── experiments/
│   ├── config.yaml           # 实验配置模板
│   └── archive.jsonl         # 公开实验记录
├── AGENTS.md                 # AI Agent 行为指南
├── CONTRIBUTING.md           # 贡献指南
├── README.md
└── LICENSE                   # Apache 2.0
```

---

## 在做什么实验

| Tag | 内容 | 状态 |
|:----|:-----|:------|
| v0.1 | 声明式布局引擎，单文件可独立运行 | ✅ **当前** |
| v0.2 | 进化循环引擎，可跑实验 | 即将发布 |
| v0.3 | 实验 archive 阅读器 + 收敛曲线 | 计划中 |

---

## License

Apache 2.0 — 可以商用、可以修改、可以发 PR。
