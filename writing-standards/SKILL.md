---
name: writing-standards
description: Bilingual (CN/EN) scientific and professional writing standard for academic papers, research reports, technical tenders and proposals, consulting and feasibility reports, business correspondence and minutes, editing and de-AI humanizing, bilingual translation, and structural linting. 适用于中英文科研论文、研究报告、技术标书与提案、策划咨询与可研报告、商务文书与会议纪要、润色改稿、双语互译及结构质检。
metadata:
  version: "2.0.0"
  base_languages: "zh-CN, en-US (UK configurable)"
---

# writing-standards

中英文科研与专业写作标准（v2.0.0）。本文件是按需加载路由器，兼容 Antigravity、Codex、ZCode、WorkBuddy 及其他遵循 `SKILL.md` 规范的 Agent。

每次任务只读取所需的 1–3 个模块，不要一次性全量加载。默认语种为 `zh-CN` 与 `en-US`；若目标期刊、客户或招标方明确要求英式英语（`en-GB`），在全文范围内切换并锁定。

## 核心原则与三级阻断契约

写作与审稿以准确、清楚、可核验为先，所有规则按阻断级别分为三档，详见表 1。

### 三级阻断契约

表 1 三级阻断契约说明

| 级别 | 含义 | 处理要求 |
| --- | --- | --- |
| `HARD_ERROR`（红线必改） | 结构破损、事实失真、合规违规、英美拼写混用或发布前硬伤 | 对外交付前必须清零，不得静默绕过 |
| `WARNING`（警告复核） | 清晰度不足、体例偏差或一致性风险 | 复核后修改；确需保留时注明理由 |
| `STYLE_PREF`（风格建议） | 节奏、用词与文体打磨 | 按体裁与读者需求取舍，不覆盖作者原声口与准确性 |

### 强制外部模板例外（`S-06`）

当招标文件评分表、甲方固定表单或目标期刊模板强制规定章号、标题或编排顺序时，以文档顶部声明例外来源与适用范围为前提，仅豁免与外部模板冲突的编号与形式要求。`E-` 系列证据、逻辑、改稿不变量及平实表达规则继续生效。可直接复制的声明块模板见 [CORE_STRUCTURE.md](references/CORE_STRUCTURE.md)。

## 按需加载路由表

下列路径均相对于本文件所在目录，各模块批次状态与规则范围见表 2，常见任务的加载组合见表 3。

### 模块清单与状态

表 2 模块路径、状态与覆盖规则

| 批次与状态 | 模块路径 | 覆盖规则与用途 |
| --- | --- | --- |
| 已就绪 · Batch 1 | [references/CORE_STRUCTURE.md](references/CORE_STRUCTURE.md) | `S-01`–`S-10`（层级编号、孤立子节、外部模板例外）；`N-01`–`N-10`（图表、国际单位制 SI、标点、缩略语、占位符、引用） |
| 已就绪 · Batch 1 | [references/CORE_EVIDENCE.md](references/CORE_EVIDENCE.md) | `E-01`–`E-08`（五层证据分级、改稿不变量、跨区一致、保留清单、去项目名检验） |
| 已就绪 · Batch 1 | [references/LANG_ZH.md](references/LANG_ZH.md) | `ZH-01`–`ZH-15`（中文自然表达 v03：意合流水句、去英式中文、反套话、停手检查） |
| 已就绪 · Batch 1 | [references/LANG_EN.md](references/LANG_EN.md) | `EN-01`–`EN-12`（英文简明科研与专业规范：Clarity & Grace、实证节奏、AI 特征词、拼写锁定） |
| 已就绪 · Batch 1 | [references/BILINGUAL_PARITY.md](references/BILINGUAL_PARITY.md) | `BI-01`–`BI-06`（双语锚定表、形合意合转换、双向去译腔、GB/T 1.1 规范动词映射） |
| 已就绪 · Batch 2 | [references/GENRE_TENDER.md](references/GENRE_TENDER.md) | `T-01`–`T-08`（投标评分映射、强制模板、商技一致、规范动词、废标终检） |
| 已就绪 · Batch 2 | [references/GENRE_ACADEMIC.md](references/GENRE_ACADEMIC.md) | `A-01`–`A-08`（引言、方法、结果与讨论 IMRaD 结构、摘要一致、可复现性、统计与 SI、引用、局限性、投稿终检） |
| 已就绪 · Batch 2 | [references/GENRE_REPORT.md](references/GENRE_REPORT.md) | `R-01`–`R-08`（结论先行、事实与假设分层、方案比选、可执行动作、风险与来源溯源） |
| 已就绪 · Batch 2 | [references/GENRE_CORRESPONDENCE.md](references/GENRE_CORRESPONDENCE.md) | `C-01`–`C-08`（正式函件要素、权责红线、纪要四分法、书面确认、脱敏终检） |
| 已就绪 · Batch 3 | [scripts/writing_lint.py](scripts/writing_lint.py)、[scripts/writing-lint.ps1](scripts/writing-lint.ps1) | 零外部依赖 Python 质检器及 Windows 启动脚本：单稿体检与 `--diff` 改稿不变量比对 |
| 已就绪 · Batch 3 | [lexicons/zh_patterns.json](lexicons/zh_patterns.json)、[lexicons/en_patterns.json](lexicons/en_patterns.json) | 中英文特征词、弱动词、同义词组与英美拼写对照词表 |
| 已就绪 · Batch 3 | [tests/](tests/) | 单元测试（`test_writing_lint.py`）、正反例样本与 Agent 评测用例 |

### 典型任务按需组合

表 3 常见任务与推荐加载模块

| 任务类型 | 建议加载模块 | 备注 |
| --- | --- | --- |
| 中文起草、润色与去套话 | `LANG_ZH.md` + `CORE_EVIDENCE.md` | 长稿涉及层级或图表时加读 `CORE_STRUCTURE.md` |
| 英文科研或专业写作润色 | `LANG_EN.md` + `CORE_EVIDENCE.md` | 需核对 `en-US` / `en-GB` 全文锁定（`EN-10`） |
| 双语互译与双语并行交付 | `BILINGUAL_PARITY.md` + `LANG_ZH.md` / `LANG_EN.md` | 先建术语与数值锚定表（`BI-01`） |
| 投标文件、技术标与商业提案 | `GENRE_TENDER.md` + `CORE_STRUCTURE.md` + `CORE_EVIDENCE.md` | 先核对评分表与 `S-06` 例外声明 |
| 学术论文与科研报告 | `GENRE_ACADEMIC.md` + `LANG_EN.md` / `LANG_ZH.md` | 核对摘要数值与统计报告（`A-02`、`A-04`） |
| 策划咨询与可行性研究报告 | `GENRE_REPORT.md` + `CORE_EVIDENCE.md` + `LANG_ZH.md` | 区分事实、假设与敏感性边界（`R-02`） |
| 正式商务函件与会议纪要 | `GENRE_CORRESPONDENCE.md` + `LANG_ZH.md` | 严守非自动成立红线与四分法（`C-02`、`C-03`） |
| 长文档结构、量值与体例审查 | `CORE_STRUCTURE.md` + `CORE_EVIDENCE.md` | 有强制外部模板时先核对 `S-06` |
| 简单查时间、单句翻译、格式微调 | 无需全量加载 | 直接完成并保持准确、不扩写 |

## 与现有工具的分工边界

三套工具职责互不重叠，引用对齐但不重复定义规则，见表 4。

表 4 三套工具职责边界与对齐关系

| 工具 | 职责边界 | 与本标准的关系 |
| --- | --- | --- |
| `writing-standards`（本技能） | 内容逻辑、结构树、科学体例、证据不变量、中英双语自然表达、文本质检 | 写作与文本质检规则唯一来源 |
| `clean-sheet` | 视觉排版、字阶字重、锐角、色彩、可缩放矢量图形（SVG）图表、离线网页与文档导出 | 其 `AP-18` 对齐引用本标准 |
| `tianye-architecture-skill` | 建筑事务所业务流（M1–M7）、新人引导、资料审计停机线、品牌 Word 抬头纸 | 其表达层对齐引用本标准 |

## 自动质检命令行用法

质检器仅依赖 Python 3.9+ 标准库。在 Windows 上建议优先运行启动脚本 `scripts/writing-lint.ps1`（自动跳过 `WindowsApps\python.exe` 空壳并启用 UTF-8 编码）：

```powershell
# 单稿体检（正式发布模式，未消占位符按 HARD_ERROR 拦截）
.\scripts\writing-lint.ps1 path\to\doc.md

# 草稿模式（N-08 降为 WARNING）、JSON 输出与拼写锁定
.\scripts\writing-lint.ps1 --draft --format json --dialect us path\to\doc.md

# 改稿不变量比对（E-02）与自检
.\scripts\writing-lint.ps1 --diff before.md after.md
.\scripts\writing-lint.ps1 --selftest
```

macOS、Linux 或已明确指定 Python 3 解释器路径的环境可直接运行 `python3 scripts/writing_lint.py`（参数相同）。存在 `HARD_ERROR` 时退出码为 `1`，否则为 `0`。

## 默认执行与审稿 5 步流

1. **定任务与路由**：确认文体、受众、语种（默认 `zh-CN` / `en-US`）及是否存在强制外部模板，按需加载 1–3 个模块。
2. **先定事实与结构**：核查证据层级、跨区数值与层级编号（`E-01`–`E-03`、`S-01`–`S-06`、`N-01`–`N-10`），严禁静默脑补。
3. **起草或改写**：中文按 `LANG_ZH.md` 执行，英文按 `LANG_EN.md` 执行，双语任务加读 `BILINGUAL_PARITY.md`；有对应文体时加读相应 `GENRE_*.md`。
4. **守住保护边界**：逐项核对 `E-02` 改稿不变量与 `E-06` 禁止误伤清单，确认未引入新冲突或未消占位符（`N-08`）；可运行 `scripts/writing-lint.ps1`（或 `writing_lint.py`）执行单稿体检与 `--diff` 比对。
5. **停手与收尾**：已准确自然的句子直接保留，不为显得改过而重写；简要报告改动摘要、实际限制及待用户确认事项。

事实依据仅限当前授权且可访问的材料；无法读取原文时说明版本与缺口。用户当前明确要求优先，发现与本标准冲突时说明差异。
