<div align="center">

# 🔍 ProcessLens

**Lightweight Process Intelligence Tracing & System Monitoring Engine**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Linux-orange)](https://github.com/gitstq/ProcessLens)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)](requirements.txt)

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

<a name="english"></a>
## 🎉 English

### Overview

ProcessLens is a powerful yet lightweight CLI tool for process lifecycle tracing, dependency analysis, and system resource monitoring. Inspired by the trending `witr` project, ProcessLens goes beyond answering "Why is this running?" to provide complete process intelligence including dependency trees, startup analysis, and real-time monitoring.

### ✨ Key Features

- 🔍 **Process Discovery** - List and search all running processes with detailed metrics
- 🌳 **Process Tree** - Visualize process hierarchy with ASCII art or Mermaid diagrams
- 🕵️ **Startup Analysis** - Understand why a process was started and trace its ancestors
- 📊 **System Statistics** - Monitor overall system resource usage
- 📈 **Real-time Monitoring** - Watch process resource usage over time
- 🎨 **Beautiful Output** - Colorized terminal output with multiple export formats
- 🚀 **Zero Dependencies** - Pure Python, no external packages required
- ⚡ **Lightning Fast** - Optimized for minimal overhead

### 🚀 Quick Start

#### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/ProcessLens.git
cd ProcessLens

# Install (optional)
pip install -e .

# Or run directly
python -m processlens
```

#### Basic Usage

```bash
# List top processes by memory usage
processlens list

# Show process details
processlens info <PID>

# Display process tree
processlens tree

# Analyze why a process is running
processlens why <PID>

# Show system statistics
processlens stats

# Find processes by name
processlens find chrome

# Monitor a process in real-time
processlens monitor <PID>

# Export process tree as Mermaid diagram
processlens export tree --format mermaid
```

### 📖 Detailed Usage

#### Process List
```bash
# Show top 50 processes sorted by CPU
processlens list -n 50 -s cpu

# Output as JSON
processlens list --json
```

#### Process Tree
```bash
# Show full process tree
processlens tree

# Show tree from specific PID
processlens tree 1

# Show with details
processlens tree -d

# Export as Mermaid diagram
processlens export tree --format mermaid > process_tree.mmd
```

#### Startup Analysis
```bash
# Analyze process startup
processlens why 1234
```

Output includes:
- Process executable and working directory
- User who started the process
- Complete ancestor chain
- Inferred startup reason (system service, SSH session, cron job, etc.)

#### Real-time Monitoring
```bash
# Monitor for 60 seconds
processlens monitor 1234

# Custom duration and interval
processlens monitor 1234 -d 300 -i 5
```

### 💡 Design Philosophy

ProcessLens was designed with the following principles:

1. **Zero Dependencies** - Uses only Python standard library for maximum portability
2. **Minimal Overhead** - Efficient /proc parsing without external system calls
3. **Developer Friendly** - Rich output formats including JSON and Mermaid diagrams
4. **Production Ready** - Handles permission errors gracefully, works with limited privileges

### 📦 Packaging & Distribution

```bash
# Build package
python -m build

# Install from wheel
pip install dist/processlens-1.0.0-py3-none-any.whl
```

### 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
## 🎉 简体中文

### 项目介绍

ProcessLens 是一个强大而轻量级的 CLI 工具，用于进程生命周期追踪、依赖分析和系统资源监控。灵感源自热门项目 `witr`，ProcessLens 不仅回答"为什么这个在运行？"，还提供完整的进程智能分析，包括依赖树、启动分析和实时监控。

### ✨ 核心特性

- 🔍 **进程发现** - 列出和搜索所有运行中的进程，附带详细指标
- 🌳 **进程树** - 使用 ASCII 艺术或 Mermaid 图表可视化进程层次结构
- 🕵️ **启动分析** - 了解进程为何启动并追踪其祖先链
- 📊 **系统统计** - 监控系统整体资源使用情况
- 📈 **实时监控** - 实时观察进程资源使用情况
- 🎨 **美观输出** - 彩色终端输出，支持多种导出格式
- 🚀 **零依赖** - 纯 Python 实现，无需外部包
- ⚡ **极速运行** - 优化设计，开销最小

### 🚀 快速开始

#### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/ProcessLens.git
cd ProcessLens

# 安装（可选）
pip install -e .

# 或直接运行
python -m processlens
```

#### 基本用法

```bash
# 按内存使用列出顶级进程
processlens list

# 显示进程详情
processlens info <PID>

# 显示进程树
processlens tree

# 分析进程为何运行
processlens why <PID>

# 显示系统统计
processlens stats

# 按名称查找进程
processlens find chrome

# 实时监控进程
processlens monitor <PID>

# 导出进程树为 Mermaid 图表
processlens export tree --format mermaid
```

### 📖 详细使用指南

#### 进程列表
```bash
# 显示按 CPU 排序的前 50 个进程
processlens list -n 50 -s cpu

# JSON 格式输出
processlens list --json
```

#### 进程树
```bash
# 显示完整进程树
processlens tree

# 从指定 PID 显示树
processlens tree 1

# 显示详细信息
processlens tree -d

# 导出为 Mermaid 图表
processlens export tree --format mermaid > process_tree.mmd
```

#### 启动分析
```bash
# 分析进程启动
processlens why 1234
```

输出包括：
- 进程可执行文件和工作目录
- 启动进程的用户
- 完整的祖先链
- 推断的启动原因（系统服务、SSH 会话、cron 任务等）

#### 实时监控
```bash
# 监控 60 秒
processlens monitor 1234

# 自定义持续时间和间隔
processlens monitor 1234 -d 300 -i 5
```

### 💡 设计理念

ProcessLens 遵循以下设计原则：

1. **零依赖** - 仅使用 Python 标准库，最大化可移植性
2. **最小开销** - 高效的 /proc 解析，无需外部系统调用
3. **开发者友好** - 丰富的输出格式，包括 JSON 和 Mermaid 图表
4. **生产就绪** - 优雅处理权限错误，在有限权限下也能工作

### 📦 打包与分发

```bash
# 构建包
python -m build

# 从 wheel 安装
pip install dist/processlens-1.0.0-py3-none-any.whl
```

### 🤝 贡献指南

欢迎贡献！请随时提交问题或拉取请求。

1. Fork 仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开拉取请求

### 📄 开源协议

本项目采用 MIT 协议 - 详见 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
## 🎉 繁體中文

### 專案介紹

ProcessLens 是一個強大而輕量級的 CLI 工具，用於行程生命週期追蹤、依賴分析和系統資源監控。靈感源自熱門專案 `witr`，ProcessLens 不僅回答「為什麼這個在執行？」，還提供完整的行程智能分析，包括依賴樹、啟動分析和即時監控。

### ✨ 核心特性

- 🔍 **行程發現** - 列出和搜尋所有執行中的行程，附帶詳細指標
- 🌳 **行程樹** - 使用 ASCII 藝術或 Mermaid 圖表視覺化行程層次結構
- 🕵️ **啟動分析** - 了解行程為何啟動並追蹤其祖先鏈
- 📊 **系統統計** - 監控系統整體資源使用情況
- 📈 **即時監控** - 即時觀察行程資源使用情況
- 🎨 **美觀輸出** - 彩色終端輸出，支援多種匯出格式
- 🚀 **零依賴** - 純 Python 實現，無需外部套件
- ⚡ **極速執行** - 優化設計，開銷最小

### 🚀 快速開始

#### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/ProcessLens.git
cd ProcessLens

# 安裝（可選）
pip install -e .

# 或直接執行
python -m processlens
```

#### 基本用法

```bash
# 按記憶體使用列出頂級行程
processlens list

# 顯示行程詳情
processlens info <PID>

# 顯示行程樹
processlens tree

# 分析行程為何執行
processlens why <PID>

# 顯示系統統計
processlens stats

# 按名稱查找行程
processlens find chrome

# 即時監控行程
processlens monitor <PID>

# 匯出行程樹為 Mermaid 圖表
processlens export tree --format mermaid
```

### 📖 詳細使用指南

#### 行程列表
```bash
# 顯示按 CPU 排序的前 50 個行程
processlens list -n 50 -s cpu

# JSON 格式輸出
processlens list --json
```

#### 行程樹
```bash
# 顯示完整行程樹
processlens tree

# 從指定 PID 顯示樹
processlens tree 1

# 顯示詳細資訊
processlens tree -d

# 匯出為 Mermaid 圖表
processlens export tree --format mermaid > process_tree.mmd
```

#### 啟動分析
```bash
# 分析行程啟動
processlens why 1234
```

輸出包括：
- 行程可執行檔和工作目錄
- 啟動行程的使用者
- 完整的祖先鏈
- 推斷的啟動原因（系統服務、SSH 會話、cron 任務等）

#### 即時監控
```bash
# 監控 60 秒
processlens monitor 1234

# 自定義持續時間和間隔
processlens monitor 1234 -d 300 -i 5
```

### 💡 設計理念

ProcessLens 遵循以下設計原則：

1. **零依賴** - 僅使用 Python 標準庫，最大化可移植性
2. **最小開銷** - 高效的 /proc 解析，無需外部系統呼叫
3. **開發者友好** - 豐富的輸出格式，包括 JSON 和 Mermaid 圖表
4. **生產就緒** - 優雅處理權限錯誤，在有限權限下也能工作

### 📦 打包與分發

```bash
# 構建包
python -m build

# 從 wheel 安裝
pip install dist/processlens-1.0.0-py3-none-any.whl
```

### 🤝 貢獻指南

歡迎貢獻！請隨時提交問題或拉取請求。

1. Fork 倉庫
2. 建立功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 開啟拉取請求

### 📄 開源協議

本專案採用 MIT 協議 - 詳見 [LICENSE](LICENSE) 文件。

---

<div align="center">

**Made with ❤️ by gitstq**

</div>
