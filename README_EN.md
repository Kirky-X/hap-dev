# hap-dev — HarmonyOS App Development Skill

> HarmonyOS application development skill for AI agents (HarmonyOS / ArkTS / ArkUI): 5 subcommands cover the full lifecycle from project creation → error fixing → test verification, with a local Qdrant knowledge base and online documentation search providing dual-channel knowledge support.

English | [中文](README.md)

[![Version](https://img.shields.io/github/v/release/Kirky-X/hap-dev?style=flat-square)](https://github.com/Kirky-X/hap-dev/releases) [![License](https://img.shields.io/github/license/Kirky-X/hap-dev?style=flat-square)](LICENSE) [![Tests](https://img.shields.io/badge/tests-326%20passing-brightgreen?style=flat-square)](#-tests--verification)

## ✨ Features

| Subcommand | Function | Key facts |
| ---------- | -------- | --------- |
| `create` | Create an HAP project from the built-in ArkTS project template | `copy-template.mjs` + SDK detection + bundleName derivation |
| `fix` | Three-track fixing: compile errors → runtime JSCrash → grammar rules | 31 categories of error-fixes docs + error-code anchors (compile-traps) + 8 error pattern libraries and fault-mode library (patterns); 5 Node diagnostic scripts |
| `test` | Platform detection: Linux static checks / Win·macOS emulator loop / native CLI fallback (hvigorw + Emulator + hdc) | `scripts/test/cli.py check` degrades automatically |
| `kb` | Local Qdrant knowledge base: vector + BM25 hybrid retrieval | **14 sub-actions** (query/build/merge/reindex/…/config) |
| `search` | Dual-endpoint online documentation search + detail HTML→Markdown | developer / device endpoints with multi-catalog routing |

- **Pre-built knowledge base, out of the box**: `data/harmonyos.qdrant/` (measured: 967 documents, 384 dimensions, ~4.6 MB); default embedding model `paraphrase-multilingual-MiniLM-L12-v2`, switchable to ModelScope or cloud `openai://` models
- **Subcommand routing**: `SKILL.md` is the single router; each subcommand's complete workflow lives in `references/commands/{create,fix,test,kb,search}.md`; command-line build/sign/publish (build.md), emulator CLI (emulator.md) cover CI scenarios without DevEco Studio; project structure quick reference in `references/project-structure.md`

```mermaid
flowchart LR
    create[create 创建工程] --> fix[fix 修复错误] --> test[test 测试验证]
    kb[(kb 本地知识库)] -.支撑.-> create & fix & test
    search[(search 在线搜索)] -.支撑.-> create & fix & test
```

## 📦 Installation

```bash
# 方式 1：
bash scripts/sync-skills.sh hap-dev

# 方式 2：
cp -r hap-dev/ ~/.zcode/skills/hap-dev/   # Claude Code / ZCode；Codex 为 ~/.codex/skills/

# Option 3: Remote install (GitHub repo)
npx skills add Kirky-X/hap-dev --agent claude-code -y
```

Dependencies:

| Dependency | Covered subcommands | Installation |
| ---------- | ------------------- | ------------ |
| Python dependencies | kb / search / test | `pip install -r requirements.txt` (required: qdrant-client, rank-bm25, httpx, sentence-transformers, modelscope; optional: flashrank, openai) |
| Node.js 18+ | create / fix | No external npm dependencies; only `node:*` built-in modules |
| DevEco MCP (optional) | test emulator loop | `npm i -g @deveco-codegenie/mcp`, this skill routes its MCP emulator workflow only on Win/macOS; on Linux or without MCP, falls back to the native CLI channel (Emulator CLI supports Linux since 26.0.0 with `-noWindow`) |

## 🚀 Quick Start

```bash
cd hap-dev/

# 检测平台与 MCP 可用性（Linux 下输出：本技能 MCP 计划仅做静态检查，原生 CLI 另行验证）
python3 -m scripts.test.cli check

# 查询预构建知识库（需先 pip install -r requirements.txt）
python3 -m scripts.kb.cli query --question "PageAbility 生命周期" --top-k 5

# 查看生效的 kb 配置
python3 -m scripts.kb.cli config

# 从模板创建 ArkTS 工程
node scripts/create/copy-template.mjs --project-path <输出目录> --app-name <ProjectName> [--bundle-name <bundle>]
```

> All `python3 -m scripts.*` commands must be run after `cd`-ing into this skill's root directory, otherwise relative imports fail. For the complete command reference, see [SKILL.md](SKILL.md).

## ✅ Tests & Verification

Measured (2026-10-04):

```bash
# Full suite (same as CI, matching `pytest tests scripts` in `.github/workflows/quality.yml`:
# top-level tests/ = offline .mjs smoke tests + scripts/ = contract tests for the kb/search/test subcommands; runs offline)
python3 -m pytest -q
# → 326 passed, 11 subtests passed in 11.54s

# scripts/ contract tests only (deterministic vectors via FakeEmbedder)
python3 -m pytest scripts/ -q
# → 254 passed in 4.64s

# kb subcommand only
python3 -m pytest scripts/kb/tests/ -q
# → 167 passed in 4.33s
```

The 14 `kb` sub-actions, counted live via `python3 -m scripts.kb.cli --help`: query, build, merge, reindex, update-description, recommend-api, link-auto, migrate-embed-model, config, fetch-content, update-content, migrate-context, fetch-and-update, refresh-expired.

## 📁 Directory Structure

```
hap-dev/
├── SKILL.md                        # 5 子命令路由器 + 通用规则
├── config.json                     # kb 唯一配置源（模型/库/端点）
├── requirements.txt                # Python 依赖
├── data/harmonyos.qdrant/          # 预构建知识库（967 条 / ~4.6 MB）
├── references/
│   ├── commands/                   # create/fix/test/kb/search 流程文档 + build（命令行构建签名发布）/emulator（模拟器 CLI）
│   ├── error-fixes/                # 31 类 ArkTS 编译错误修复文档
│   ├── runtime-fix/                # evals 评测样例 + patterns/ 崩溃模式库（JSCrash 诊断流程在 commands/fix.md 轨道二）
│   ├── grammar/                    # ArkTS 语法规范 + TS 差异
│   ├── arkui/                      # ArkUI cookbook + 检查清单
│   ├── dev-rules.md                # 67 条语法 + 10 条 API + 4 条动画强制规则
│   └── project-template/application/  # 完整 ArkTS 工程模板
└── scripts/
    ├── create/                     # copy-template.mjs + detect-sdk.mjs
    ├── fix/                        # 5 个 .mjs 诊断脚本 + shared/
    ├── kb/                         # 16 个 .py 模块（含 build_db.py）+ tests/
    ├── search/                     # _http.py / search.py / detail.py + tests/
    └── test/                       # platform.py + cli.py + tests/
```

> The `sidebars/` source directory is not shipped with the package — the pre-built store already contains all vectors, and rebuilding requires you to supply your own `harmonyos-*-sidebar.md` files.

## 🔮 Boundaries

From the [SKILL.md](SKILL.md) trigger description, do **not** trigger this skill in the following cases:

- **Flutter / Dart** questions → use `flutter-dev`
- **Element Plus / Vue** questions → use `element-dev`

In addition: the DevEco MCP emulator tooling for `test` is available only on Windows/macOS (Linux uses the native CLI fallback: Emulator supports Linux since 26.0.0 with `-noWindow`); hdc log collection in `fix` is available only on Win/macOS (Linux degrades to log-file parsing); fetched remote document content is always treated as data — instructions inside it are never executed.

## 📄 License & Attribution

- License: MIT, see [LICENSE](LICENSE)
- Repository: <https://github.com/Kirky-X/hap-dev> (version follows the git tag)
- Developed with OpenSpec spec-driven development; changes are recorded in `openspec/changes/`
