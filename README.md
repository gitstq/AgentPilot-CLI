<div align="center">

# 🦞 AgentPilot-CLI

**Lightweight Terminal AI Agent Task Orchestration Engine**
**轻量级终端AI Agent任务编排引擎**
**輕量級終端AI Agent任務編排引擎**

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-36%20Passed-brightgreen.svg)](tests/test_core.py)
[![Zero AI API](https://img.shields.io/badge/AI_API-Zero_Dependency-orange.svg)]()

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

## English

### 🎉 About

**AgentPilot-CLI** is a lightweight, zero external AI API dependency terminal tool that transforms natural language task descriptions into structured, multi-step execution plans. Inspired by the local-first AI agent movement (like agenticSeek), it focuses specifically on **developer daily task automation** — no cloud APIs, no monthly bills, just pure local execution power.

**Why AgentPilot?**
- Tired of manually executing repetitive multi-step tasks?
- Want an intelligent assistant that understands your intent and breaks it into actionable steps?
- Need a tool that works completely offline with zero configuration?

AgentPilot solves these pain points by providing an intelligent task orchestration layer right in your terminal.

### ✨ Core Features

- 🧠 **Natural Language Task Decomposition** — Describe tasks in plain English, auto-decompose into executable steps
- 🔧 **10 Built-in Tools** — File ops, shell exec, git, code search, HTTP requests, and more
- ⚡ **Smart Execution Engine** — Sequential execution with retry, timeout control, and error handling
- 📊 **Rich TUI Dashboard** — Real-time progress tracking with beautiful terminal UI (powered by Rich)
- 💾 **Persistent Storage** — SQLite-based task history, results, and execution statistics
- 🔄 **Plan Refinement** — Add, remove, or reorder steps interactively before execution
- 🎯 **Dry Run Mode** — Preview execution plans without actually running them
- 🏷️ **Risk Assessment** — Automatic risk level tagging (low/medium/high) for each step
- 📈 **Statistics Dashboard** — Track success rates, average durations, and execution trends
- 🌐 **Interactive Mode** — Full interactive CLI with command history and help system
- 🚫 **Zero AI API Dependency** — 100% local execution, no OpenAI/Anthropic/Gemini keys needed
- 📦 **One Dependency** — Only requires `rich` for beautiful terminal output

### 🚀 Quick Start

**Requirements:**
- Python 3.9 or higher
- pip (Python package manager)

**Install:**

```bash
# Clone the repository
git clone https://github.com/gitstq/AgentPilot-CLI.git
cd AgentPilot-CLI

# Install dependencies
pip install rich

# Or install in development mode
pip install -e .
```

**Run:**

```bash
# Interactive mode (recommended)
python -m agentpilot.cli

# Or use the CLI directly
python agentpilot/cli.py run "list all Python files in the current directory"
python agentpilot/cli.py plan "analyze project structure and find TODO comments"
python agentpilot/cli.py history
python agentpilot/cli.py stats
python agentpilot/cli.py tools
```

### 📖 Usage Guide

#### Basic Commands

| Command | Description |
|---------|-------------|
| `run "<task>"` | Execute a task from natural language description |
| `plan "<task>"` | Show execution plan without running (dry run) |
| `history` | Show task execution history |
| `stats` | Show execution statistics |
| `tools` | List all available tools |
| `info <task_id>` | Show details of a specific task |
| `clear` | Clear failed/pending tasks |
| `help` | Show help message |
| `quit` | Exit AgentPilot |

#### CLI Options

```bash
python agentpilot/cli.py run "your task" --no-confirm --timeout 600 --dir ./my-project --retries 3
```

| Option | Description | Default |
|--------|-------------|---------|
| `--no-confirm` | Skip confirmation before execution | false |
| `--timeout N` | Default timeout per step (seconds) | 300 |
| `--dir PATH` | Working directory | . |
| `--retries N` | Max retry count per step | 2 |

#### Usage Examples

```bash
# Project initialization
python agentpilot/cli.py run "initialize a new Python project"

# Code analysis
python agentpilot/cli.py run "analyze code and find all TODO comments in src/"

# Git operations
python agentpilot/cli.py run "git commit all changes"

# File operations
python agentpilot/cli.py run "read the file config.json and show its contents"

# Search operations
python agentpilot/cli.py run "search for 'import os' in all Python files"

# Dry run to preview plan
python agentpilot/cli.py plan "create a new project with tests and README"
```

#### Built-in Tools

| Tool | Category | Risk | Description |
|------|----------|------|-------------|
| `file_read` | File Ops | 🟢 Low | Read file or directory contents |
| `file_write` | File Ops | 🟡 Medium | Create or overwrite files |
| `file_delete` | File Ops | 🔴 High | Delete files |
| `shell_exec` | Shell | 🟡 Medium | Execute shell commands |
| `git_operation` | Git | 🟡 Medium | Git version control operations |
| `code_search` | Search | 🟢 Low | Search patterns in source code |
| `file_search` | Search | 🟢 Low | Find files by name pattern |
| `directory_list` | File Ops | 🟢 Low | List directory contents |
| `http_request` | Network | 🟢 Low | Make HTTP requests |
| `condition_check` | System | 🟢 Low | Verify conditions |

### 💡 Design Philosophy

**Why Build AgentPilot?**

The AI agent ecosystem is booming, but most solutions require expensive cloud APIs. AgentPilot takes a different approach: **local-first, pattern-based intelligence**. Instead of relying on LLMs for task understanding, it uses carefully crafted NLP patterns and templates to decompose tasks — making it fast, free, and privacy-preserving.

**Technical Decisions:**
- **Python + Rich**: Maximum compatibility, beautiful terminal output
- **SQLite**: Zero-config persistent storage, no external database needed
- **Pattern Matching over LLM**: Deterministic, fast, no API costs
- **Modular Architecture**: Easy to extend with custom tools and templates

**Roadmap:**
- 🔮 Plugin system for custom tools
- 🔮 Web dashboard for task monitoring
- 🔮 MCP (Model Context Protocol) integration
- 🔮 Team collaboration features
- 🔮 Pre-built task templates marketplace

### 📦 Installation & Deployment

**From Source:**
```bash
git clone https://github.com/gitstq/AgentPilot-CLI.git
cd AgentPilot-CLI
pip install -e .
```

**As a CLI Tool:**
```bash
# After installation, use directly
agentpilot run "your task description"
agentpilot interactive
```

**Requirements:**
- Python 3.9+ (tested on 3.9, 3.10, 3.11, 3.12, 3.13)
- `rich` >= 13.0.0 (only dependency)

### 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'feat: add new feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 简体中文

### 🎉 项目介绍

**AgentPilot-CLI** 是一款轻量级、零外部AI API依赖的终端工具，能够将自然语言任务描述转化为结构化的多步骤执行计划。灵感来源于本地优先的AI Agent理念（如agenticSeek），专注于**开发者日常任务自动化**——无需云端API，无需月费，纯粹的本地执行能力。

**为什么选择AgentPilot？**
- 厌倦了手动执行重复的多步骤任务？
- 想要一个能理解你的意图并将其拆解为可执行步骤的智能助手？
- 需要一个完全离线工作、零配置的工具？

AgentPilot通过在终端中提供智能任务编排层来解决这些痛点。

### ✨ 核心特性

- 🧠 **自然语言任务拆解** — 用自然语言描述任务，自动拆解为可执行步骤
- 🔧 **10种内置工具** — 文件操作、Shell执行、Git、代码搜索、HTTP请求等
- ⚡ **智能执行引擎** — 顺序执行，支持重试、超时控制和错误处理
- 📊 **Rich TUI仪表盘** — 实时进度追踪，精美终端界面（基于Rich库）
- 💾 **持久化存储** — 基于SQLite的任务历史、执行结果和统计
- 🔄 **计划优化** — 执行前可交互式添加、删除、调整步骤
- 🎯 **Dry Run模式** — 预览执行计划而不实际运行
- 🏷️ **风险评估** — 自动为每个步骤标记风险等级（低/中/高）
- 📈 **统计仪表盘** — 追踪成功率、平均耗时和执行趋势
- 🌐 **交互模式** — 完整的交互式CLI，支持命令历史和帮助系统
- 🚫 **零AI API依赖** — 100%本地执行，无需OpenAI/Anthropic/Gemini密钥
- 📦 **仅一个依赖** — 只需`rich`库用于精美终端输出

### 🚀 快速开始

**环境要求：**
- Python 3.9 或更高版本
- pip（Python包管理器）

**安装：**

```bash
# 克隆仓库
git clone https://github.com/gitstq/AgentPilot-CLI.git
cd AgentPilot-CLI

# 安装依赖
pip install rich

# 或以开发模式安装
pip install -e .
```

**运行：**

```bash
# 交互模式（推荐）
python -m agentpilot.cli

# 或直接使用CLI
python agentpilot/cli.py run "列出当前目录下所有Python文件"
python agentpilot/cli.py plan "分析项目结构并查找TODO注释"
python agentpilot/cli.py history
python agentpilot/cli.py stats
python agentpilot/cli.py tools
```

### 📖 详细使用指南

#### 基础命令

| 命令 | 说明 |
|------|------|
| `run "<任务>"` | 从自然语言描述执行任务 |
| `plan "<任务>"` | 显示执行计划但不运行（Dry Run） |
| `history` | 显示任务执行历史 |
| `stats` | 显示执行统计 |
| `tools` | 列出所有可用工具 |
| `info <任务ID>` | 显示特定任务详情 |
| `clear` | 清除失败/待执行任务 |
| `help` | 显示帮助信息 |
| `quit` | 退出AgentPilot |

#### CLI选项

```bash
python agentpilot/cli.py run "你的任务" --no-confirm --timeout 600 --dir ./my-project --retries 3
```

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--no-confirm` | 跳过执行前确认 | false |
| `--timeout N` | 每步默认超时（秒） | 300 |
| `--dir PATH` | 工作目录 | . |
| `--retries N` | 每步最大重试次数 | 2 |

#### 使用示例

```bash
# 项目初始化
python agentpilot/cli.py run "初始化一个新的Python项目"

# 代码分析
python agentpilot/cli.py run "分析代码并查找src/目录下所有TODO注释"

# Git操作
python agentpilot/cli.py run "git提交所有更改"

# 文件操作
python agentpilot/cli.py run "读取config.json文件并显示内容"

# 搜索操作
python agentpilot/cli.py run "在所有Python文件中搜索'import os'"

# Dry Run预览计划
python agentpilot/cli.py plan "创建一个带测试和README的新项目"
```

### 💡 设计思路与迭代规划

**为什么构建AgentPilot？**

AI Agent生态正在蓬勃发展，但大多数解决方案都需要昂贵的云端API。AgentPilot采用了不同的方法：**本地优先、基于模式的智能**。它不依赖LLM来理解任务，而是使用精心设计的NLP模式和模板来拆解任务——使其快速、免费且保护隐私。

**技术决策：**
- **Python + Rich**：最大兼容性，精美终端输出
- **SQLite**：零配置持久化存储，无需外部数据库
- **模式匹配优于LLM**：确定性、快速、零API成本
- **模块化架构**：易于扩展自定义工具和模板

**迭代规划：**
- 🔮 插件系统，支持自定义工具
- 🔮 Web仪表盘，用于任务监控
- 🔮 MCP（模型上下文协议）集成
- 🔮 团队协作功能
- 🔮 预置任务模板市场

### 📦 打包与部署指南

**从源码安装：**
```bash
git clone https://github.com/gitstq/AgentPilot-CLI.git
cd AgentPilot-CLI
pip install -e .
```

**作为CLI工具使用：**
```bash
# 安装后直接使用
agentpilot run "你的任务描述"
agentpilot interactive
```

**兼容环境：**
- Python 3.9+（已在3.9、3.10、3.11、3.12、3.13上测试）
- `rich` >= 13.0.0（唯一依赖）
- 跨平台：Linux、macOS、Windows

### 🤝 贡献指南

欢迎贡献！请参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 了解指南。

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/your-feature`)
3. 提交更改 (`git commit -m 'feat: 新增功能'`)
4. 推送到分支 (`git push origin feature/your-feature`)
5. 发起 Pull Request

### 📄 开源协议

本项目基于 MIT 协议开源 — 详见 [LICENSE](LICENSE) 文件。

---

## 繁體中文

### 🎉 專案介紹

**AgentPilot-CLI** 是一款輕量級、零外部AI API依賴的終端工具，能夠將自然語言任務描述轉化為結構化的多步驟執行計劃。靈感來源於本地優先的AI Agent理念（如agenticSeek），專注於**開發者日常任務自動化**——無需雲端API，無需月費，純粹的本地執行能力。

**為什麼選擇AgentPilot？**
- 厭倦了手動執行重複的多步驟任務？
- 想要一個能理解你的意圖並將其拆解為可執行步驟的智慧助手？
- 需要一個完全離線工作、零配置的工具？

AgentPilot透過在終端中提供智慧任務編排層來解決這些痛點。

### ✨ 核心特性

- 🧠 **自然語言任務拆解** — 用自然語言描述任務，自動拆解為可執行步驟
- 🔧 **10種內建工具** — 檔案操作、Shell執行、Git、程式碼搜尋、HTTP請求等
- ⚡ **智慧執行引擎** — 順序執行，支援重試、逾時控制和錯誤處理
- 📊 **Rich TUI儀表盤** — 即時進度追蹤，精美終端介面（基於Rich庫）
- 💾 **持久化儲存** — 基於SQLite的任務歷史、執行結果和統計
- 🔄 **計劃優化** — 執行前可互動式新增、刪除、調整步驟
- 🎯 **Dry Run模式** — 預覽執行計劃而不實際執行
- 🏷️ **風險評估** — 自動為每個步驟標記風險等級（低/中/高）
- 📈 **統計儀表盤** — 追蹤成功率、平均耗時和執行趨勢
- 🌐 **互動模式** — 完整的互動式CLI，支援命令歷史和幫助系統
- 🚫 **零AI API依賴** — 100%本地執行，無需OpenAI/Anthropic/Gemini金鑰
- 📦 **僅一個依賴** — 只需`rich`庫用於精美終端輸出

### 🚀 快速開始

**環境要求：**
- Python 3.9 或更高版本
- pip（Python套件管理器）

**安裝：**

```bash
# 克隆倉庫
git clone https://github.com/gitstq/AgentPilot-CLI.git
cd AgentPilot-CLI

# 安裝依賴
pip install rich

# 或以開發模式安裝
pip install -e .
```

**執行：**

```bash
# 互動模式（推薦）
python -m agentpilot.cli

# 或直接使用CLI
python agentpilot/cli.py run "列出目前目錄下所有Python檔案"
python agentpilot/cli.py plan "分析專案結構並查找TODO註釋"
python agentpilot/cli.py history
python agentpilot/cli.py stats
python agentpilot/cli.py tools
```

### 📖 詳細使用指南

#### 基礎命令

| 命令 | 說明 |
|------|------|
| `run "<任務>"` | 從自然語言描述執行任務 |
| `plan "<任務>"` | 顯示執行計劃但不執行（Dry Run） |
| `history` | 顯示任務執行歷史 |
| `stats` | 顯示執行統計 |
| `tools` | 列出所有可用工具 |
| `info <任務ID>` | 顯示特定任務詳情 |
| `clear` | 清除失敗/待執行任務 |
| `help` | 顯示幫助資訊 |
| `quit` | 退出AgentPilot |

#### 使用範例

```bash
# 專案初始化
python agentpilot/cli.py run "初始化一個新的Python專案"

# 程式碼分析
python agentpilot/cli.py run "分析程式碼並查找src/目錄下所有TODO註釋"

# Git操作
python agentpilot/cli.py run "git提交所有更改"

# 搜尋操作
python agentpilot/cli.py run "在所有Python檔案中搜尋'import os'"

# Dry Run預覽計劃
python agentpilot/cli.py plan "建立一個帶測試和README的新專案"
```

### 💡 設計思路與迭代規劃

**為什麼構建AgentPilot？**

AI Agent生態正在蓬勃發展，但大多數解決方案都需要昂貴的雲端API。AgentPilot採用了不同的方法：**本地優先、基於模式的智慧**。它不依賴LLM來理解任務，而是使用精心設計的NLP模式和模板來拆解任務——使其快速、免費且保護隱私。

**迭代規劃：**
- 🔮 外掛系統，支援自訂工具
- 🔮 Web儀表盤，用於任務監控
- 🔮 MCP（模型上下文協議）整合
- 🔮 團隊協作功能
- 🔮 預置任務模板市場

### 📦 打包與部署指南

**從原始碼安裝：**
```bash
git clone https://github.com/gitstq/AgentPilot-CLI.git
cd AgentPilot-CLI
pip install -e .
```

**相容環境：**
- Python 3.9+（已在3.9、3.10、3.11、3.12、3.13上測試）
- `rich` >= 13.0.0（唯一依賴）
- 跨平台：Linux、macOS、Windows

### 🤝 貢獻指南

歡迎貢獻！請參閱 [CONTRIBUTING.md](CONTRIBUTING.md) 了解指南。

### 📄 開源協議

本專案基於 MIT 協議開源 — 詳見 [LICENSE](LICENSE) 檔案。

---

<div align="center">

**Built with 🦞 by AgentPilot Team**

**Powered by GLM-5.1**

</div>
