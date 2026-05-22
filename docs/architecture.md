# MiMo Docs Copilot — System Architecture

## Overview

MiMo Docs Copilot scans undocumented legacy codebases and generates comprehensive documentation through a 4-stage multi-Agent pipeline. Unlike MiMoForge (which generates code), this tool **understands and documents existing code**.

## Pipeline Architecture

```
Target Codebase
    │
    ▼
┌─────────────────────────────────────────────┐
│            Code Scanner (Static)             │
│  • File discovery & language detection       │
│  • AST-like parsing (classes, funcs, imports)│
│  • Metadata extraction                       │
└────────────────────┬────────────────────────┘
                     │ FileInfo[]
                     ▼
┌─────────────────────────────────────────────┐
│         Orchestrator (4-Stage Pipeline)      │
│                                             │
│  [1] Scanner Agent  → Structural Report     │
│       │ architecture pattern, module map,   │
│       │ dependency graph, key abstractions  │
│       ▼                                     │
│  [2] Analyzer Agent → Quality Report        │
│       │ complexity hotspots, tech debt,     │
│       │ security concerns, testability      │
│       ▼                                     │
│  [3] Generator Agent → Documentation        │
│       │ README.md, API Reference,           │
│       │ Architecture Guide                  │
│       ▼                                     │
│  [4] Validator Agent → Accuracy Check       │
│       │ factual accuracy, completeness,     │
│       │ consistency with actual code        │
│                                             │
└────────────────────┬────────────────────────┘
                     │
                     ▼
            Generated Documentation
            (docs_output/*.md)
```

## Key Design Decisions

### 1. Static Scanner + AI Agent Hybrid
The code scanner uses regex-based parsing (no AST compilation dependency) to extract metadata. AI Agents then analyze the metadata + source content for deeper understanding.

### 2. MiMo 100K Context Utilization
MiMo-V2.5-Pro's 100K context window is critical here — we need to feed large amounts of source code into the Analyzer and Generator Agents. The scanner pre-filters and summarizes to fit within context limits.

### 3. Validator Feedback Loop
The Validator Agent checks generated docs against actual code symbols. If inaccuracies are found, the Generator re-runs with validation feedback — ensuring factual accuracy.

### 4. Model-Agnostic Architecture
Same as MiMoForge — supports Anthropic Claude, MiMo, and any OpenAI-compatible API via a pluggable provider layer.

## Differences from MiMoForge

| Aspect | MiMoForge | MiMo Docs Copilot |
|--------|-----------|-------------------|
| Purpose | Generate new code | Document existing code |
| Input | YAML task description | Directory path (codebase) |
| Pipeline | 5 Agents (Architect→Developer→Reviewer→Tester→Documenter) | 4 Agents (Scanner→Analyzer→Generator→Validator) |
| Output | Source code + tests + docs | README + API docs + architecture guide |
| Key Capability | Code generation | Code comprehension |
| Agent Skills | Architecture design, code writing | Code analysis, quality assessment, documentation writing |
