# Natural Chinese Writing Skill (v2.0.0)

面向中英文科研与专业写作的双语标准与自动质检工具包。帮助 AI 在学术论文、研究报告、技术标书、策划咨询、商务函件、会议纪要及双语互译中保持结构清晰、证据严谨、表达自然，并守住原意、数字、限定条件与规范动词不变量。

## 仓库结构

v2.0.0 采用两层架构，并附带 Antigravity 全局插件包。各目录职责见表 1。

表 1 仓库目录与用途

| 目录或文件 | 用途 | 入口 |
| --- | --- | --- |
| `writing-standards/` | 核心标准层：9 个按需加载规则模块（结构/体例、证据、中文 v03、英文、双语、投标、学术、报告、函件）、中英文词表、零依赖 Python 质检器、单元测试与评测用例 | [writing-standards/SKILL.md](writing-standards/SKILL.md) |
| `studio-work-standards/` | 同事工作流兼容层：保留 `studio-work-standards` 技能名与工作/维护参考，写作类任务统一路由至 `writing-standards/`；原 `language_standard.md` 保留为 v02 至 v03 的兼容指针 | [studio-work-standards/SKILL.md](studio-work-standards/SKILL.md) |
| `plugins/antigravity/` | Antigravity 全局插件包（`plugin.json`、`rules/AGENTS.md`、`skills/writing-standards/SKILL.md`），用于在全局对话中按需激活本标准 | [plugins/antigravity/](plugins/antigravity/) |
| `install_and_test.md` | 跨平台安装、质检脚本运行与校验说明（Antigravity、Codex、ZCode、WorkBuddy） | [install_and_test.md](install_and_test.md) |

## 快速开始

1. **按需读规则**：打开 [writing-standards/SKILL.md](writing-standards/SKILL.md)，按任务类型加载 1–3 个模块，不要一次性全量读入。
2. **安装到平台**：按 [安装与验证说明](install_and_test.md) 部署到 Antigravity、Codex、ZCode 或 WorkBuddy。WorkBuddy 与 ZCode 的实际安装及自动触发仍需在对应设备验证。
3. **运行自动质检**：在 Windows 下使用 `writing-standards/scripts/writing-lint.ps1`（自动避开 `WindowsApps\python.exe` 空壳），macOS/Linux 使用 `python3 writing-standards/scripts/writing_lint.py`。支持单稿体检、`--draft` 草稿模式、`--diff` 改稿不变量比对与 `--selftest`。

## 工具分工边界

- `writing-standards`（本仓库）：内容逻辑、层级结构、科学体例、证据不变量、中英文自然表达与文本质检。
- `clean-sheet`：视觉排版、字阶字重、锐角、色彩、可缩放矢量图形（SVG）图表及离线文档导出（其 `AP-18` 对齐引用本标准）。
- `tianye-architecture-skill`：已拆分为独立仓库维护，负责建筑事务所业务流（M1–M7）、新人引导、资料审计停机线与品牌 Word 抬头纸，地址见 [PuArchitect/tianye-architecture-skill](https://github.com/PuArchitect/tianye-architecture-skill)。

## 维护说明

本仓库规则以版本目录和 `manifest.json` 校验和为准；个人副本修改后请独立维护并重新验证，技能不会自动同步或创建定时任务。原同事版 `language_standard.md` v02 全部内容已无删减迁入 [LANG_ZH.md](writing-standards/references/LANG_ZH.md)。
