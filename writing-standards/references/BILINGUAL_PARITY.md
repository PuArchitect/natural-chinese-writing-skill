# 中英双语对等与转换规范（BILINGUAL_PARITY）

本文件规定中英双语交付件、双向翻译与多语种技术文书的对等锚定、句法转换、去翻译腔与规范情态动词映射规则（规则编号 `BI-01`–`BI-06`）。

**适用基准**：
- 英文部分默认锁定 **US English**（若项目要求 UK English，须在锚定表中显式声明，见 [LANG_EN.md](LANG_EN.md) `EN-10`）。
- 中文部分遵循 [LANG_ZH.md](LANG_ZH.md)；证据、改稿不变量与保护清单遵循 [CORE_EVIDENCE.md](CORE_EVIDENCE.md)；编号、图表、SI 单位与标点遵循 [CORE_STRUCTURE.md](CORE_STRUCTURE.md)。
- 规范情态动词锚定 **GB/T 1.1-2020** 与 **ISO/IEC Directives, Part 2**。

**严重度标签**：
- **`HARD_ERROR`（红线必改）**：锚定表缺失/冲突、编号错位、规范情态动词偏移、条件漏译、日期或单位换算错误，交付前必须清零。
- **`WARNING`（警告复核）**：直译腔、欧化中文、形合意合未转换、双语括号过度堆砌，须复核修正或记录例外。
- **`STYLE_PREF`（风格建议）**：按受众阅读习惯调整的润色优化，不得破坏双语对等与法律含义。

## 1 术语、数值与结构锚定（Anchoring & Structural Parity）

### 1.1 BI-01 `HARD_ERROR`（红线必改）：术语与关键数值双语锚定表（Terminology & Key-Number Parity Table）

凡属双语并行交付件（合同附件、双语标书、研究报告、产品规格书）或多章翻译项目，开工前必须建立并维护 **双语锚定表**，将专有名词、项目/客户名称、核心技术术语、KPI、面积/金额/工期与计量单位做 **1:1 锁定**。全文严禁在不同章节出现未经登记的译名变体或口径漂移。

**可直接复制的锚定表模板**：

| 类别（Category） | 中文标准表述（ZH） | 英文标准表述（EN） | 数值/单位/口径（Value & Basis） | 备注/禁混词（Notes / Do Not Mix） |
|---|---|---|---|---|
| 项目名 | `<项目全称>` | `<Official Project Name>` | — | 合同封面与页眉保持一致 |
| 委托方 | `<业主/客户名称>` | `<Client Legal Name>` | — | 勿与 *user / operator* 混用 |
| 核心术语 | `计容建筑面积` | `Floor Area Ratio (FAR)-counted gross floor area` | `m²`（保留 1 位小数） | 勿与 *total Gross Floor Area (GFA)* 混写 |
| 关键指标 | `年运行能耗强度` | `annual energy use intensity (EUI)` | `kWh/(m²·a)` | 与汇总表、摘要及图注一致 |
| 里程碑 | `竣工验收` | `final acceptance` | `YYYY-MM-DD` | 勿混写为 *substantial completion* |
| 拼写锁定 | — | `US English` | — | 如改为 UK English 须在此注明 |

- **校验联动**：锚定表中的数值与单位须同时满足 `CORE_STRUCTURE.md` `N-03`（SI 空格与单位正体）及 `CORE_EVIDENCE.md` `E-03`（跨章节数值一致）。

### 1.2 BI-02 `HARD_ERROR`（红线必改）：结构编号与交叉引用 1:1 对齐（Structural & Cross-Reference Alignment）

中英文版本的文档骨架必须保持 **1:1 编号映射**，严禁因篇幅或语序调整而对单一语种独立重新编号、合并章节或删减条目：

- **章节编号**：如中文 `2.1.2` ↔ 英文 `2.1.2`（不得因英文拆分段落就改成 `2.1.2` + `2.1.3`）。
- **图表编号**：如 `表 3` ↔ `Table 3`，`图 2-1` ↔ `Figure 2-1`（编号顺序与引用位置一一对应）。
- **公式与附录**：如 `式 (4)` ↔ `Equation (4)` / `Eq. (4)`，`附录 A` ↔ `Appendix A`。
- **合同条款与响应矩阵**：条文序号、列表序号及交叉引用（如 `见第 4.2 条` ↔ `see Section 4.2`）必须同步核对。

**例外**：若因外部强制模板（见 `CORE_STRUCTURE.md` `S-06`）导致其中一语种采用固定表格字段编号，必须在双语锚定表顶部明确登记映射对照关系。

## 2 双向句法转换与去翻译腔（Transfer & Anti-Translationese）

### 2.1 BI-03 `WARNING`（警告复核）：形合 ↔ 意合双向结构转换（Hypotaxis ↔ Parataxis Conversion）

英语偏重 **形合（hypotaxis）**，依赖显式主语、时态、冠词与关系从句组织句法；中文偏重 **意合（parataxis）**，依赖事理顺序、时间先后与主题承接推进流水句。双向转换必须重构句法，不能逐词硬译。

- **EN → ZH（化繁为流水）**：拆解嵌套的关系从句、介词短语和分词短语；按“条件/时间 → 动作 → 结果”铺开短句；删去冗余代词（“它/他们/其”）与多余连词（“因此/并且/从而”）。
- **ZH → EN（补足显式骨架）**：补全中文省略的语法主语、动词时态与冠词（`a / an / the`）；明确分句间的逻辑连接（*because*, *when*, *while*, *so that*）；避免英文逗号拼接长流水句（comma splice）。

**双向转换实操对比**：

| 方向 | 原文（Source） | 生硬直译（Avoid） | 自然转换（Prefer） |
|---|---|---|---|
| **EN → ZH** | *The facade louvers, which were adjusted after the August glare survey, reduced afternoon peak cooling loads by 12% while maintaining views to the courtyard.* | 那些在八月眩光调查之后被调整的立面百叶，在维持庭院视野的同时减少了 12% 的下午峰值冷负荷。 | 八月眩光调查后调整了立面百叶。改造保留了庭院视线，同时将午后峰值冷负荷降低了 12%。 |
| **ZH → EN** | 施工前核对预埋件标高，发现偏差超 5 mm 立即暂停安装，报监理复核后再继续。 | Before construction check embedded part elevation, find deviation over 5 mm immediately stop installation, report supervisor recheck then continue. | Before installation, the crew checks embedded-plate elevations. If a deviation exceeds 5 mm, work stops until the supervisor verifies the correction. |

- **语义守恒边界**：拆句或补主语时严禁擅自虚构责任方（例如中文未写明主体时，英文不得随意填成 *the client*，须查原文或标待确认，见 `CORE_EVIDENCE.md` `E-02`）。

### 2.2 BI-04 `WARNING`（警告复核）：双向去翻译腔（Bidirectional Anti-Translationese）

重点排查两类高频失真：**中式英文套译（Chinglish calques）** 与 **欧化中文（English-ized Chinese）**。

**A. 中式英文套译（ZH → EN）**

| 常见中式源语 | 生硬套译（Avoid） | 地道英文替换（Prefer） |
|---|---|---|
| 深度赋能 | *deeply empower* | *enable [team] to [action] / expand [capability]* |
| 打造闭环 | *build a closed loop* | *close the feedback cycle / track issues from logging to verification* |
| 充分发挥……作用 | *give full play to [X]* | *make full use of [X] / rely on [X] for [result]* |
| 高质量发展 | *high-quality development* | *sustainable growth / durable performance / higher-quality delivery*（按具体语境） |
| 根据实际情况 | *according to the actual situation* | *based on site conditions / as conditions require* |
| 高度重视 | *attach great importance to* | *prioritize / treat [X] as a top priority* |
| 作出不懈努力 | *make unremitting efforts* | *work steadily to / continue to*（有实证数据则直接写成果） |

**B. 欧化中文（EN → ZH）**

| 欧化中文病灶（Avoid） | 问题说明 | 自然中文改法（Prefer） |
|---|---|---|
| `通过对于……的实施从而实现了……` | 介词套嵌 + 名词化 + 冗余因果连词 | 实施……后，……（或直接写“……使……达到……”） |
| `作为……之一`（无必要时） | 英文 *one of the...* 硬套 | 直接写所属类别或具体排名（如“列入……名录”“位居前三”） |
| `进行一个……的动作` | 虚动词 + 抽象名词冗余 | 直接使用实义动词（“测试”“核对”“提交”） |
| `该方案被专家组所评估并通过了` | 冗余被动“被……所……” | 专家组评估并通过了该方案 |
| `一个关于如何降低长期运营成本的有效的设计方案` | 超长左置定语与“的”字链 | 一套能降低长期运营成本的设计方案 |

- **保护边界**：若“闭环”“赋能”等词出现在客户直接引语或法定合同原文中，不得擅自更改（见 `CORE_EVIDENCE.md` `E-06`）。

### 2.3 BI-05 `WARNING`（警告复核）：行内双语括号克制原则（Inline Bilingual Parenthetical Discipline）

行内双语括号仅在 **首次出现且确实需要消歧、保证合同精确度或方便读者检索** 时使用，如 `建筑信息模型（Building Information Modeling, BIM）` 或 `floor area ratio (容积率)`。

- **应加**：专有法规名称、存在多义风险的技术术语、跨法域合同核心定义（首次出现加注一次即可）。
- **不加**：通用日常词汇（如“会议（meeting）”“方案（plan）”）、已在双语锚定表中锁定的简称、同一章节内的第二次及后续出现。
- **反例**：❌ *本阶段（Stage）由设计团队（Design Team）根据业主需求（Client Brief）完成初步方案（Schematic Design）。*
- **正例**：✅ *本阶段由设计团队依据业主任务书完成初步设计（Schematic Design, SD）。*（后续直接写 `SD` 或“初步设计”。）

## 3 BI-06 `HARD_ERROR`（红线必改）：规范情态动词与终审对等核查（Normative Modal Verbs & Parity Checklist）

### 3.1 规范情态动词映射（GB/T 1.1-2020 / ISO/IEC Directives, Part 2）

在标准规范、技术规格书、合同条款与合规要求中，情态动词直接决定法律与履约义务强度。双语互译时必须严格按以下映射执行，**任何强弱偏移均判定为 `HARD_ERROR`**：

| 条款类别（Provision Type） | 中文规范用词（GB/T 1.1-2020） | 英文规范用词（ISO/IEC Directives, Part 2） | 否定形式（ZH ↔ EN） | 关键禁忌与说明 |
|---|---|---|---|---|
| **要求（强制义务）** | `必须` / `应` | **`shall`** | `不应` / `不得` ↔ **`shall not`** | 严禁用 `will` 代替合同或规范义务（`will` 仅表客观陈述/将来事实） |
| **外部必然约束** | `必须`（法定/物理） | **`must`** | `不得` / `禁止` ↔ **`must not`** | ISO 语义下 `must` 仅限外部法律或物理规律导致的必然约束，不用于创设文档自身条款义务 |
| **推荐** | `宜` | **`should`** | `不宜` ↔ **`should not`** | 表示优先推荐，偏离时需说明正当理由 |
| **允许** | `可` | **`may`** | `不必` ↔ **`need not`** | 注意区分 `may not`（不得/可能不）与 `need not`（无需）；表达“不必”时禁用 `must not` |
| **可能性 / 能力** | `可能` / `能` | **`can`**（能力/可能性）/ **`might`**（不确定推测） | `不能` ↔ **`cannot`** / `可能不` ↔ **`might not`** | 描述物理能力、系统容量或客观可能性用 `can`；表达待验证的推测用 `might` |

- **正反例（`will` vs `shall`）**：
  - ❌ *The contractor will submit monthly safety logs by the fifth business day.*（义务强度弱化，易引发争议。）
  - ✅ *The contractor shall submit monthly safety logs by the fifth business day.* ↔ *承包方应于每月第 5 个工作日结束前提交安全日志。*
- **正反例（`need not` vs `must not`）**：
  - ❌ *Existing non-load-bearing partitions must not be replaced unless damaged.*（把“不必”误译为“严禁”。）
  - ✅ *Existing non-load-bearing partitions need not be replaced unless damaged.* ↔ *既有非承重隔墙若未损坏，不必更换。*

### 3.2 双语并排终审自检表（Side-by-Side Parity Review Checklist）

对外交付双语稿件前，逐项核对以下 6 个高频漂移点：

| 检查项 | 核对要点 | 常见失误示例 | 严重度 |
|---|---|---|---|
| **1. 漏译前提条件** | `若/除非/仅限/在……条件下`（*if / unless / only / subject to*）是否两侧完整 | 英文漏掉 *subject to site approval* | `HARD_ERROR` |
| **2. 义务强度偏移** | 逐句核查 `应/不得/宜/可/不必` ↔ `shall / shall not / should / may / need not` | 中文“宜采用”，英文写成 *shall adopt* | `HARD_ERROR` |
| **3. 日期格式歧义** | 统一采用 ISO 8601 **`YYYY-MM-DD`**（如 `2026-04-03`），避免纯数字斜杠日期 | `03/04/2026` 在美式与英式间混淆为 3 月 4 日或 4 月 3 日 | `HARD_ERROR` |
| **4. 单位换算与舍入漂移** | 公制/英制转换、货币单位（万 vs million）及小数位两侧一致，标明换算基准 | 中文“1,200 万元”误译为 *1.2 million CNY*（应为 *12 million CNY*） | `HARD_ERROR` |
| **5. 编号与交叉引用** | 章节号、图表号、公式号、附录字母 1:1 对齐（`BI-02`） | 中文 `图 4` 在英文中错写成 `Figure 3` | `HARD_ERROR` |
| **6. 拼写锁定与术语一致** | 英文全文锁定 US 或 UK（`EN-10`）；中英文术语严格服从锚定表（`BI-01`） | 前文 *program*、后文 *programme* | `HARD_ERROR` |

## 4 自动检查与人工复核分工（Lint Coverage & Human Review）

待 Batch 3 `scripts/writing_lint.py` 交付后，双语文件按以下分工核查：

| 规则编号 | 严重度 | 自动检查范围（`writing_lint.py`） | 必须人工 / Agent 复核 |
|---|---|---|---|
| `BI-01` | `HARD_ERROR` | 提取数字、单位、核心专名比对差异 | 核实锚定表定义是否准确完整 |
| `BI-02` | `HARD_ERROR` | 对比中英文标题层级、编号序列、图表 ID | 检查强制外部模板例外声明 |
| `BI-03` | `WARNING` | 中文长定语/英文长从句密度提示 | 判断形合/意合重构是否自然且无语义漂移 |
| `BI-04` | `WARNING` | 常见中式套译与欧化中文词表提示 | 辨别引文、合同专语与合理语境 |
| `BI-05` | `WARNING` | 高频重复行内括号双语注释提示 | 判断首次出现是否确需消歧 |
| `BI-06` | `HARD_ERROR` | 规范情态动词配对提示、斜杠日期警告、数量级检查 | 逐条确认法律义务、条件从句与单位换算口径 |
