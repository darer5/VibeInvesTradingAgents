# 2026-05-23 A-Share Multi-Agent Dependency Refactoring Design

本设计旨在精简项目 `TradingAgents-astock` 的依赖配置，清理由于 upstream 继承以及开发历史遗留的冗余包与物理残留文件。整个重构遵循“系统性思考”与“第一性原理”，确保项目在精简后体积更轻量，同时保证 100% 的运行稳定性。

## 1. 目标与成功指标

*   **减少攻击面与依赖维护成本**：从运行时中移除完全未被使用的 7 个外部顶级库。
*   **清理物理残留文件**：删除项目根目录下由于命令误执行遗留的垃圾文件。
*   **确保零破坏（Zero-Regression）**：精简之后，本地所有的单元测试和回归测试（`pytest`）必须全部通过，CLI/Web 正常运行。

## 2. 详细设计与变更内容

### 2.1 依赖关系优化 (`pyproject.toml`)

我们在核心和辅助源码（包含 `tradingagents/`, `cli/`, `web/`, `tests/` 等）中提取了全部的 `import` 指令。结果证实以下 7 个顶级库属于无用冗余依赖，将其从 `project.dependencies` 块中剥离。

被移除的包如下：
- `backtrader`：代码库内无引用。
- `langchain-experimental`：代码库内无引用。
- `parsel`：底层解析已由 akshare 等封装完毕，本库未使用。
- `pytz`：由 `pandas` 间接管理，无需作为顶级依赖。
- `redis`：项目设计明确采用“零 MongoDB/Redis 重依赖”的轻量化部署，此包无用。
- `tqdm`：代码内无直接调用，作为间接依赖自动管理即可。
- `setuptools`：保留在 `[build-system]` 构建段中，但在运行时 `[project.dependencies]` 中属于冗余。

> **特别注意**：`fpdf2` 必须保留。虽然代码中不直接 `import fpdf2`，但其实际提供的 Python 包名为 `fpdf`，被网页端 `web/` 模块广泛使用。

### 2.2 残留垃圾清理

彻底删除以下项目根目录下误操作生成的无用大文本日志：
- `[DELETE] =2.0.0`
- `[DELETE] =4.14.0`

### 2.3 本地虚拟环境刷新流程

1. 卸载多余的外部依赖，释放本地环境空间：
   ```bash
   .venv/bin/pip uninstall -y backtrader langchain-experimental parsel redis tqdm
   ```
2. 重新以可编辑模式构建本地项目，刷新依赖解析链：
   ```bash
   .venv/bin/pip install -e .
   ```

---

## 3. 验证计划

为了证明精简行为没有任何副作用，我们必须通过以下两个环节进行系统验证：

### 3.1 自动化测试
*   使用 pytest 执行所有的单测，从物理上验证重构没有引发 `ImportError` 或运行期异常：
    ```bash
    .venv/bin/pytest
    ```

### 3.2 手动功能确认
*   启动项目内置命令行确保其正常装载：
    ```bash
    .venv/bin/tradingagents --help
    ```
