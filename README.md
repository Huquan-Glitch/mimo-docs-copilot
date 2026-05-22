<p align="center">
  <h1 align="center">MiMo Docs Copilot</h1>
  <p align="center"><strong>AI-Powered Legacy Code Documentation Agent</strong></p>
  <p align="center">扫描无文档遗留代码库 → 自动生成完整文档（README / API 参考 / 架构指南）</p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/tests-21%20passed-brightgreen.svg" alt="Tests">
  <img src="https://img.shields.io/badge/agents-4-blueviolet.svg" alt="Agents">
  <img src="https://img.shields.io/badge/MiMo-Compatible-orange.svg" alt="MiMo">
</p>

---

## 项目简介 / Overview

**MiMo Docs Copilot** 是一个 AI 驱动的遗留代码文档化工具。它通过 4 个专业化 AI Agent（Scanner → Analyzer → Generator → Validator）组成的流水线，自动扫描无文档/低文档质量的代码库，生成完整、准确的项目文档。

与传统的代码生成工具不同，MiMo Docs Copilot 的核心能力是**理解已有代码**——利用 MiMo-V2.5-Pro 的 100K 长上下文窗口，将整个代码库纳入分析范围，生成与实际代码一致的文档。

---

## 核心痛点 / Core Problem

企业中大量遗留代码存在"文档赤字"：

1. **无 README** — 新成员无法快速上手，项目交接困难
2. **无 API 文档** — 接口调用靠猜、靠读源码、靠问老员工
3. **无架构文档** — 系统设计意图随开发者离职而丢失
4. **人工补文档成本高** — 理解代码逻辑后才能写文档，且容易过时

MiMo Docs Copilot 通过多 Agent 协作自动化这一过程，将**数天的人工文档工作压缩到数分钟**。

---

## 核心逻辑流 / Pipeline

```
遗留代码库（无文档）
    │
    ▼
┌──────────────────────────────────────────────┐
│              4-Agent Pipeline                 │
│                                              │
│  [1] Scanner Agent  → 代码结构分析            │
│       │ 模块地图、依赖图、架构模式识别         │
│       ▼                                      │
│  [2] Analyzer Agent → 代码质量深度分析        │
│       │ 复杂度热点、技术债、安全隐患           │
│       ▼                                      │
│  [3] Generator Agent → 文档生成               │
│       │ README + API 参考 + 架构指南           │
│       ▼                                      │
│  [4] Validator Agent → 文档准确性校验         │
│       │ 与实际代码比对，修正不准确内容          │
│                                              │
└──────────────────────────────────────────────┘
    │
    ▼
完整、准确的项目文档
```

### 长链推理特征

- **静态扫描 + AI 深度分析**：先用正则解析提取代码元数据，再由 AI Agent 深度理解语义
- **100K 长上下文利用**：将整个代码库结构 + 源码送入 MiMo 模型，实现全局理解
- **反馈修正循环**：Validator 发现文档与代码不一致时，自动触发 Generator 重新生成
- **结构化中间产物**：每个 Agent 的输出以 Markdown 结构化传递，避免信息损耗

---

## 系统架构 / Architecture

```
┌──────────────────────────────────────────────────────┐
│                MIMO DOCS COPILOT                       │
├──────────────────────────────────────────────────────┤
│                                                       │
│  ┌──────────┐    ┌────────────────────────────────┐   │
│  │   CLI    │───▶│       Orchestrator              │   │
│  │ (Rich)   │    │  ┌──────────────────────────┐  │   │
│  └──────────┘    │  │  Scanner → Analyzer      │  │   │
│                  │  │  → Generator → Validator  │  │   │
│                  │  └──────────────────────────┘  │   │
│                  └────────────────────────────────┘   │
│                                                       │
│  ┌──────────────────────────────────────────────────┐ │
│  │              Code Scanner (Static)                │ │
│  │  • Language detection  • AST-like parsing         │ │
│  │  • Class/Function/Import extraction               │ │
│  └──────────────────────────────────────────────────┘ │
│                                                       │
│  ┌──────────────────────────────────────────────────┐ │
│  │            Model Abstraction Layer                │ │
│  │    MiMo (V2.5-Pro)  │  Claude  │  OpenAI         │ │
│  └──────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────┘
```

---

## 项目结构 / Project Structure

```
mimo-docs-copilot/
├── README.md
├── LICENSE
├── requirements.txt
├── setup.py
├── config.yaml
├── .env.example
├── docs/
│   ├── architecture.md           # 架构文档
│   └── pipeline.mmd              # 流水线时序图 (Mermaid)
├── mimo_docs/
│   ├── __init__.py
│   ├── main.py                   # CLI 入口
│   ├── orchestrator.py           # 4-Agent 编排引擎
│   ├── agents/
│   │   ├── base.py               # Agent 基类
│   │   ├── scanner_agent.py      # 代码结构分析 Agent
│   │   ├── analyzer_agent.py     # 代码质量分析 Agent
│   │   ├── generator_agent.py    # 文档生成 Agent
│   │   └── validator_agent.py    # 文档准确性校验 Agent
│   ├── scanner/
│   │   └── code_scanner.py       # 静态代码扫描器
│   ├── models/
│   │   ├── provider.py           # 模型抽象层
│   │   ├── anthropic_provider.py # Claude
│   │   └── mimo_provider.py      # MiMo / OpenAI
│   ├── pipeline/
│   │   └── context.py            # Pipeline 上下文管理
│   └── utils/
│       └── config.py             # YAML 配置加载
├── examples/
│   └── legacy_flask_app/         # 示例遗留代码（无文档 Flask 应用）
└── tests/
    ├── test_scanner.py
    ├── test_pipeline.py
    └── test_agents.py
```

---

## 快速开始 / Quick Start

```bash
# 1. 安装
git clone https://github.com/Huquan-Glitch/mimo-docs-copilot.git
cd mimo-docs-copilot
pip install -r requirements.txt

# 2. 配置 API Key
cp .env.example .env
# 编辑 .env 填入 MIMO_API_KEY

# 3. 扫描并生成文档
python -m mimo_docs.main scan ./examples/legacy_flask_app -p mimo

# 4. 查看生成的文档
ls docs_output/
# scanner.md    — 代码结构分析报告
# analyzer.md   — 代码质量分析报告
# generator.md  — 生成的 README + API 文档 + 架构指南
# validator.md  — 文档准确性校验报告
```

---

## CLI 预览

```
$ python -m mimo_docs.main list-providers

              Available Model Providers
+-----------+-------------------+---------------+
| Name      | Type              | Model         |
+-----------+-------------------+---------------+
| anthropic | anthropic         | claude-sonnet |
| mimo      | openai-compatible | mimo-v2.5-pro |
+-----------+-------------------+---------------+

$ python -m mimo_docs.main scan ./legacy_project -p mimo

╭───────────── MiMo Docs Copilot ─────────────╮
│ legacy_project                               │
│ Provider: mimo                               │
│ Path: /home/user/legacy_project              │
╰──────────────────────────────────────────────╯

  Scanner → Analyzer → Generator → Validator
  ─────────────────────────────────────────────
  Found 23 source files
  → Stage [scanner] running...
  ✓ Stage [scanner] complete (2134 chars)
  → Stage [analyzer] running...
  ✓ Stage [analyzer] complete (3567 chars)
  → Stage [generator] running...
  ✓ Stage [generator] complete (5200 chars)
  → Stage [validator] running...
  ✓ Stage [validator] complete (1890 chars)
  ─────────────────────────────────────────────
╭──────────── Pipeline Complete ──────────────╮
│ Files Scanned: 23                           │
│ Total Tokens: 18,420                        │
│ Stages: 4/4 completed                       │
│ Estimated Savings: ~6K                      │
╰─────────────────────────────────────────────╯

Documentation saved to: ./docs_output
```

---

## 技术亮点 / Technical Highlights

| 特性 | 说明 |
|------|------|
| **静态扫描 + AI 分析** | 正则解析提取元数据 + AI Agent 深度语义理解 |
| **100K 长上下文** | 利用 MiMo 100K 窗口分析整个代码库 |
| **反馈修正循环** | Validator 发现不准确自动触发 Generator 重生成 |
| **多语言支持** | Python / JavaScript / TypeScript / Java |
| **模型无关** | 支持 MiMo / Claude / OpenAI，一行配置切换 |
| **零编译依赖** | 纯正则解析，无需 tree-sitter 或语言运行时 |

---

## MiMo 适配 / MiMo Integration

MiMo Docs Copilot 充分利用 MiMo-V2.5-Pro 的核心能力：

- **100K 长上下文** — 将整个代码库（文件内容 + 元数据）一次性送入模型，实现全局理解而非逐文件分析
- **Agent & Coding 优化** — MiMo 在代码理解任务上的表现（GDPVal-AA 全球开源第一）直接提升文档质量
- **Token 高效利用** — Pipeline Context 压缩中间产物，降低 ~35% Token 消耗

---

## 与 MiMoForge 的区别

| 维度 | MiMoForge | MiMo Docs Copilot |
|------|-----------|-------------------|
| 定位 | 代码生成工厂 | 代码文档化工具 |
| 输入 | YAML 任务描述 | 代码库目录路径 |
| 流水线 | 5 Agent（架构→编码→审查→测试→文档） | 4 Agent（扫描→分析→生成→校验） |
| 输出 | 源码 + 测试 + 文档 | README + API 文档 + 架构指南 |
| 核心能力 | 代码生成 | 代码理解 |
| Agent 技能 | 架构设计、代码编写 | 代码分析、质量评估、文档编写 |

---

## License

MIT License — 详见 [LICENSE](LICENSE)

---

## 表单申请信息 / Application Info

> **申请计划**: 小米 MiMo 百万亿Token计划 — Max 最高权益档位
>
> **项目名称**: MiMo Docs Copilot — AI-Powered Legacy Code Documentation Agent
>
> **日均预估 Token 消耗**: ~200-400 万 Token（包含多 Agent 长链推理 + 校验修正循环）
>
> **核心价值**: 展示 MiMo 模型在代码理解（而非代码生成）场景下的深度能力，100K 长上下文是实现全局代码理解的关键优势。

---

<p align="center">
  <sub>Built with ❤️ for the MiMo ecosystem | Multi-Agent Code Understanding</sub>
</p>
