# Spatial Cognitive Substrate

> **给 LLM Agent 装上空间推理能力，再让它们学会自己改进自己。**
> Spatial reasoning for LLM agents, evolutionary self-improvement built in.

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)]()
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## 为什么需要这个框架？

LLM 可以说"把桌子放在窗户旁边"，但永远算不出那张桌子的坐标。
LLM 可以优化一段代码的参数，但不会自己决定"该停在这里了"。

空间认知基座解决了这两个问题：

1. **空间推理** — 把自然语言空间描述翻译为可计算的几何约束
2. **自我改进** — Agent 自动分析自身表现、提出改进方案、验证效果、锁定最优配置

---

## 核心机制

### 空间推理引擎

```
自然语言 → 约束提取 → 几何求解 → 六维验证 → 输出坐标
```

六维验证检查：边界完整性 · 重叠 · 通道宽度 · 可达性 · 朝向 · 人因工程

基于 shapely，纯 CPU 运行，无 GPU 依赖。

### 自我改进进化循环

```
MetaAgent分析Archive → 提出改进方案 → 执行评估 → 写入Archive → 收敛判定 → 锁定
```

受 Meta FAIR 的 HyperAgents 论文启发，我们在生产环境中验证了完整的循环。

---

## 实验数据

| Agent | 优化前 | 优化后 | 改进幅度 | 代数 |
|:------|:------:|:------:|:--------:|:----:|
| 代码生成（Codex） | 4719ms | **3920ms** | −17% | 5 |
| 视觉分析（Bailian） | 14992ms | **2121ms** | −86% | 3 |
| SVG制图（OpenClaw） | 80% viewBox | **100%** | +20% | 3 |
| 文档审计（Hermes） | ❌ 不稳定 | 框架正确终止 | — | 1 |

关键发现：**约束输出格式比优化输入描述有效一个数量级**（−86% vs −14%）。

---

## 快速上手

```bash
# 空间推理（pip 安装，即将发布）
pip install spatial-primitives

# 或者直接使用源码
from src.spatial_primitives import distance, channel_width, path_exists

# 计算两个物体之间的距离
dist = distance((0, 0), (3, 4))  # 返回 5.0

# 检查通道宽度是否达标
result = channel_width(objects, min_width=1.5)

# 运行进化循环优化你的 Agent
python src/evolution_engine.py --experiment experiments/config.yaml --auto
```

---

## 项目结构

```
spatial-cognitive-substrate/
├── src/
│   ├── spatial_primitives.py   # 空间原语库（shapely 后端）
│   ├── evolution_engine.py     # 进化循环引擎
│   └── api_cache.py            # API 响应缓存层
├── docs/
│   ├── theory.md               # 技术深潜：实验发现与理论连接
│   └── architecture.md         # 架构说明
├── experiments/
│   ├── config.yaml             # 实验配置模板
│   └── archive.jsonl           # 实验数据归档（脱敏）
├── skills/                     # Agent 技能定义
│   └── sample/SKILL.md
├── AGENTS.md                   # AI Agent 行为指南
├── CONTRIBUTING.md             # 贡献指南
└── README.md
```

---

## 引用

```bibtex
@software{spatial_cognitive_substrate_2026,
  title = {Spatial Cognitive Substrate: Self-Improving Multi-Agent System},
  year = {2026},
  url = {https://github.com/your-org/spatial-cognitive-substrate}
}
```

---

**License:** Apache 2.0 · **状态:** 研究验证阶段 · **PR welcomed**
