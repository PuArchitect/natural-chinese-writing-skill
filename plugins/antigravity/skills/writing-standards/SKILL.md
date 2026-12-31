---
name: writing-standards
description: >-
  Bilingual (CN/EN) scientific and professional writing, editing, translation,
  and linting standards v2.0.0. Activates for academic papers, technical
  tenders, consulting/feasibility reports, formal correspondence, meeting
  minutes, anti-AI-tell polishing, and bilingual parity checks.
metadata:
  version: "2.0.0"
  base_languages: "zh-CN, en-US (UK configurable)"
  source_repo: "https://github.com/PuArchitect/natural-chinese-writing-skill"
---

# writing-standards（Antigravity 插件入口）

本插件是 `writing-standards` v2.0.0 的轻量级路由包装，完整规范资产、词表、质检脚本与测试集位于本机仓库目录：

- 规范根路径：`D:\GeminiWorkspace\projects\natural-chinese-writing-skill\writing-standards\`
- 完整路由文件：`D:\GeminiWorkspace\projects\natural-chinese-writing-skill\writing-standards\SKILL.md`
- 质检脚本：`D:\GeminiWorkspace\projects\natural-chinese-writing-skill\writing-standards\scripts\writing-lint.ps1`

## 按需加载指引

开始起草、改写、翻译或审校前，先读取完整路由 `SKILL.md`，再按任务加载 1–3 个对应模块：

- `references/CORE_STRUCTURE.md`：`S-01`–`S-10`（层级编号、孤立子节、外部模板例外）、`N-01`–`N-10`（图表、国际单位制 `SI`、标点、缩略语、占位符、引用）
- `references/CORE_EVIDENCE.md`：`E-01`–`E-08`（五层证据分级、改稿不变量、跨区一致、保留清单、去项目名检验）
- `references/LANG_ZH.md`：`ZH-01`–`ZH-15`（中文自然表达 v03：意合流水句、去英式中文、反套话、停手检查）
- `references/LANG_EN.md`：`EN-01`–`EN-12`（英文简明科研与专业规范：清晰度、实证节奏、套话特征簇、拼写锁定）
- `references/BILINGUAL_PARITY.md`：`BI-01`–`BI-06`（双语锚定表、形合意合转换、双向去译腔、规范情态动词映射）
- `references/GENRE_TENDER.md`：`T-01`–`T-08`（投标文件、技术标与商业提案）
- `references/GENRE_ACADEMIC.md`：`A-01`–`A-08`（学术论文与科研/技术报告）
- `references/GENRE_REPORT.md`：`R-01`–`R-08`（策划咨询与可行性研究报告）
- `references/GENRE_CORRESPONDENCE.md`：`C-01`–`C-08`（正式商务文书与会议纪要）

## 自动质检快捷命令

在 PowerShell 中调用封装脚本（自动避开 WindowsApps 空占位命令并启用 UTF-8）：

```powershell
# 单稿体检（正式发布模式；草稿阶段可加 --draft）
& "D:\GeminiWorkspace\projects\natural-chinese-writing-skill\writing-standards\scripts\writing-lint.ps1" "<file.md>"

# 改稿前后不变量比对（E-02）
& "D:\GeminiWorkspace\projects\natural-chinese-writing-skill\writing-standards\scripts\writing-lint.ps1" --diff "<before.md>" "<after.md>"
```

**边界提醒**：本技能只管内容逻辑、结构、体例、证据不变量与语言质量；视觉排版与导出交由 `clean-sheet`，建筑事务所项目流与品牌抬头纸交由 `tianye-architecture-skill`。
