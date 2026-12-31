# 英文简明科研与专业写作规范（LANG_EN）

本文件规定英文科研论文、技术标书、咨询报告与商务文书的清晰度、句法卫生、实证节奏与编辑边界（规则编号 `EN-01`–`EN-12`）。

**适用基准**：
- 默认采用 **US English**（除非目标期刊、客户或招标文件明确要求 UK English，见 `EN-10`）。
- 风格锚点：*Style: Lessons in Clarity and Grace*（Williams & Bizup）、*The Sense of Style*（Pinker）、*Nature* / *The Economist* 简明写作原则、ISO 24495-1 Plain Language。
- 实证锚点：`REINHART-STYLE-2025`、`GUDE-2026`、`DESAIRE-2023`、`ZHENG-2026`、`OPACE-2026`、`JAKESCH-2023`、`CREANGA-2026`（详见第 6 节；本文不虚构未核实的阈值或书目编号）。
- 配合文件：层级与体例见 [CORE_STRUCTURE.md](CORE_STRUCTURE.md)，证据与改稿不变量见 [CORE_EVIDENCE.md](CORE_EVIDENCE.md)，中英双语对等见 [BILINGUAL_PARITY.md](BILINGUAL_PARITY.md)。

**严重度标签**：
- **`HARD_ERROR`（红线必改）**：拼写混用、破坏保护清单、术语擅改等阻断发布的问题，对外交付前必须清零。
- **`WARNING`（警告复核）**：清晰度、句法负担、AI 腔簇或限定语失准问题，须修改或记录合理例外。
- **`STYLE_PREF`（风格建议）**：按体裁与读者需求取舍的表达优化，不得牺牲准确度与作者原有声口。

## 1 清晰度与信息流（Clarity & Information Flow）

### 1.1 EN-01 `WARNING`（警告复核）：人物作主语，动作作谓语（Characters as Subjects, Actions as Verbs）

将动作还原为具体动词，把真实的执行者或研究对象放到主语位置，拆解“僵尸名词”（nominalizations）与空壳轻动词搭配。

- **实证依据**：`REINHART-STYLE-2025` 报告，经对齐训练的 LLM 产出名词化结构的频率约为人类基线的 `2.1×`。
- **常见替换**：

| 冗赘名词化（Avoid） | 清晰动词（Prefer） |
|---|---|
| *conduct an evaluation of* | *evaluate* |
| *make a determination regarding* | *determine* |
| *perform an analysis of* | *analyze* |
| *reach a decision about* | *decide* |
| *provide an explanation for* | *explain* |

- **正反例**：
  - ❌ *The implementation of the policy led to a reduction in energy demand across the three buildings.*
  - ✅ *The policy reduced energy demand across the three buildings.*
- **保护边界**：已定型的专业术语与方法名保留名词形式（如 *linear regression*, *accessibility*, *structural damping*, *initialization*），参见 `CORE_EVIDENCE.md` `E-06`。

### 1.2 EN-02 `WARNING`（警告复核）：旧信息引出新信息（Old-to-New Cohesion: Topic → Stress Flow）

遵循 **Topic → Stress** 信息流：句首用简短、读者已熟悉的上下文（old information）承接前句，把核心新结论、关键数据或转折放在句尾重音位置（stress position）。删除机械堆在句首的拐杖过渡词（如 *Furthermore*, *Moreover*, *Additionally*, *Consequently*）。

- **正反例**：
  - ❌ *Thermal comfort dropped sharply during peak hours. Moreover, the inadequate ventilation rate of the north atrium was confirmed by the sensor logs.*（句首突然抛出陌生新概念，句尾却是低信息量动词 *was confirmed*。）
  - ✅ *Thermal comfort dropped sharply during peak hours. Sensor logs linked the drop to low ventilation in the north atrium.*（*the drop* 承接前句，核心原因 *low ventilation in the north atrium* 落于句尾。）
- **操作要点**：当逻辑关系已由信息衔接自然显现时，直接删去句首副词；确需标明因果、对比或条件时，优先用准确的关系词（*because*, *although*, *when*, *whereas*）。

### 1.3 EN-03 `WARNING`（警告复核）：窗格透明风格（Classic "Windowpane" Style）

让读者直接透过文字看到对象与论据，删去冗余元话语（metadiscourse）与舞台报幕（stage directions），如 *In this section, we will now examine...*、*It is important to note that...*、*Interestingly,...*、*It goes without saying that...*。

- **正反例**：
  - ❌ *It is important to note that, in this section, we will now examine how the facade louver geometry affects summer cooling loads.*
  - ✅ *This section compares summer cooling loads across three louver geometries.*
- **保护边界**：长篇论文或技术标书开篇的路标句（roadmap）可精简保留一句，但不得在每一小节重复“下面我将分析”。若限定语确实表达证据等级（如 *Under dry-bulb temperatures above 32 °C*），必须保留（见 `EN-09` 与 `E-02`）。

### 1.4 EN-04 `STYLE_PREF`（风格建议）：按信息焦点选语态（Voice by Focus, Not Dogma）

主动语态与被动语态没有绝对优劣，选择依据是 **责任归属** 与 **信息焦点**：

- **优先主动语态**：需要明确施事者、合同责任或决策主体时（*The structural team verified the anchor bolts.*，优于 *The anchor bolts were verified.*）。
- **保留被动语态**：受事对象、试验样本、工艺或合规状态本身就是旧信息主题，且施事者显而易见或无关紧要时（*Samples were cured at 20 °C for 28 days before compression testing.*）。
- **判断准则**：改语态后若让句子衔接更生硬（违背 `EN-02`）或模糊了合同责任主体（违背 `E-02`），应维持原语态。

## 2 句法清障与实证节奏（Syntactic Hygiene & Empirical Rhythm）

### 2.1 EN-05 `WARNING`（警告复核）：削减 LLM 高频堆叠句法（Prune Overrepresented LLM Syntax）

重点清理两类在对齐模型中显著过量的句法，以及多层嵌套的从句链：

1. **句尾连续挂接的现在分词分句（trailing `-ing` participle clauses）**：`REINHART-STYLE-2025` 报告，GPT-4o 使用此类结构的频率约为人类基线的 `5.3×`。
2. **`that` 从句作主语（`that`-clause subjects）**：同期报告约 `2.6×` 于人类基线，会拖慢读者找到主句谓语的速度。
3. **多层嵌套从句（nested subordination）**：一句内出现两层以上 `which` / `that` / `although` / 分词嵌套时，应拆句或提前主干。

- **正反例（句尾 `-ing` 堆叠）**：
  - ❌ *The team redesigned the atrium skylight, reducing peak solar heat gain by 18%, improving daylight uniformity, and creating a more welcoming entry.*
  - ✅ *The team redesigned the atrium skylight. The new glazing cut peak solar heat gain by 18% and raised daylight uniformity in the entry.*（删去无法核实的形容词 *more welcoming*，若确需评价舒适度须补依据。）
- **正反例（`that` 从句主语）**：
  - ❌ *That the contractor delayed foundation waterproofing by three weeks affected the interior fit-out schedule.*
  - ✅ *The three-week delay in foundation waterproofing pushed back interior fit-out.*
- **保护边界**：单个精准的伴随分词短语若语义紧贴主句且无歧义，不必机械拆分；拆改时严禁将关联或可能结果升级为确定因果（见 `E-01`、`E-02`）。

### 2.2 EN-06 `STYLE_PREF`（风格建议）：句长离散度与节奏控制（Sentence-Length Dispersion & Anti-Pseudo-Rules）

消除连续 3 句及以上长度高度趋同、结构单调的平调连串。调顺方式仅限 **拆分长句、合并过碎短句、删去冗余从句**，严禁靠填充废话制造节奏变化。

- **实证依据**：
  - `GUDE-2026` 发现，2025 年经对齐训练的模型将短句（1–15 tokens）占比压缩至 `1%–4%`，而人类基线为 `32%–33%`。
  - `ZHENG-2026` 发现，在 International Conference on Learning Representations (ICLR) 评审中，人类审稿人对篇内句长标准差（SD）更高的论文给出更一致的高分。
  - `DESAIRE-2023` 等早期学术文本计量研究同样表明，人类科学写作在句子结构与长度分布上呈现出自然的变化幅度。
- **明令禁止的伪规则（Debunked Pseudo-Rules）**：
  - ❌ **禁止设定固定平均句长硬指标**（如“每句必须 15–20 词”）。不同体裁、学科与信息密度要求天然不同。
  - ❌ **禁止设定句长变异系数（CV）或标准差（SD）及格线**。`OPACE-2026` 证明，单一句长离散度指标在区分文本质量与来源上检出效能很弱。
  - ❌ **禁止人为拉高生僻词比例或强制替换常用词**。`JAKESCH-2023` 与 `CREANGA-2026` 均表明，刻意追求词汇多样性或用生僻词替代常见词会降低可读性与信任度，反而适得其反。

## 3 AI 腔特征簇、限定语校准与一致性（AI-Tell Clusters, Calibration & Consistency）

### 3.1 EN-07 `WARNING`（警告复核）：按特征簇清除 AI 套话词（AI-Tell Cluster Elimination）

针对宣传性拔高与 LLM 高频陈词，**按特征簇与语境密集度判定**，不做“见一词就报警”的机械审查。同一段落内同时出现多个下列词汇，或缺乏具体事实支撑时，应替换为平实、具体的表述。

| 高频 AI 套话簇（Negative Examples） | 更具体的平实替代思路（Plain Replacements） |
|---|---|
| *delve (into)* | *examine, analyze, inspect, review* |
| *leverage* | *use, apply, rely on* |
| *empower* | *enable, allow, give [group] access to*（写出具体权限或能力） |
| *tapestry / beacon / testament* | 直接删除，改为具体事实或证据 |
| *pivotal* | *key, central, critical*（说明为何关键） |
| *holistic* | *full, integrated, end-to-end*（列明覆盖范围） |
| *seamless* | *smooth, uninterrupted, compatible*（给出接口或故障率） |
| *paradigm shift / game-changer* | *major change* 或写明具体改变幅度与对照基线 |
| *robust* | *reliable, stable under [condition], fault-tolerant* |
| *comprehensive* | 列明覆盖对象，而非只写泛词 |
| *underscore* | *highlight, show, confirm*（按证据强度选用） |
| *foster* | *encourage, support, build* |
| *landscape*（抽象隐喻） | *market, field, regulatory context, sector* |

- **领域正当例外（Do Not Flag）**：专业术语中的本义用法必须保留，例如统计学中的 *robust regression* / *robust standard error*，建筑与规划中的 *landscape architecture* / *urban landscape*，以及结构工程或金融中的合规固定术语（如 *financial leverage*）。
- **正反例**：
  - ❌ *This comprehensive study delves into the holistic energy landscape, leveraging robust modeling to underscore pivotal opportunities that foster seamless grid integration.*
  - ✅ *This study models hourly demand across 12 buildings to test how on-site batteries reduce peak grid imports.*

### 3.2 EN-08 `WARNING`（警告复核）：消除否定排比、凑三与虚假范围（Negative Parallelism, Rule-of-Three & False Ranges）

排查四类高密度模板修辞：

1. **机械否定排比（negative parallelism）**：*not just X, but Y* / *not only X, but also Y*（无纠错必要时直接陈述事实）。
2. **凑三排比（rule-of-three padding）**：为节奏硬凑三个空洞形容词或名词（*fast, reliable, and scalable*）。
3. **虚假范围（false ranges）**：使用 *ranging from X to Y*，但 X 与 Y 不在同一连续尺度上。
4. **回避系动词（copula avoidance）**：用 *serves as / stands as / represents* 替代简单的 *is* 或 *are*。

- **正反例**：
  - ❌ *The platform is not just a monitoring tool, but a catalyst for change—fast, reliable, and scalable—serving as the hub for everything ranging from HVAC valves to long-term sustainability goals.*
  - ✅ *The platform monitors HVAC valves, records hourly energy use, and exports CSV reports for annual emissions accounting.*
- **保护边界**：真实事实纠错的对比（*The failure occurred in the anchor plate, not the weld.*）和同尺度真实区间（*Pipe diameters ranged from 50 mm to 200 mm.*）必须保留。拆改否定排比时不得扩大为更强的绝对断言。

### 3.3 EN-09 `WARNING`（警告复核）：校准认知限定语（Calibrated Epistemic Hedging）

依据证据强度选用准确动词，既不夸大也不含糊叠加。

| 证据层级 | 推荐表述 | 应避免 |
|---|---|---|
| 确定验证 / 实验直接证明 | *demonstrates, confirms, establishes, reduces X by 14%* | *proves beyond doubt, revolutionizes* |
| 较强支持 / 一致证据 | *indicates, supports, is consistent with* | *proves*（证据不足时越级） |
| 初步线索 / 探索性推断 | *suggests, appears to, may indicate* | *may potentially possibly suggest*（多重堆叠限定） |
| 观察性相关 | *correlates with, is associated with* | *causes, drives, leads to* |
| 条件约束结论 | *under condition X, [result]* | 省略前提条件后的全称断言 |

- **联动规则**：严格遵循 `CORE_EVIDENCE.md` `E-01`（五层证据分级）与 `E-02`（改稿不变量）。润色时不得把 *suggests* 改成 *demonstrates*，也不得删除 *under ambient temperatures below 5 °C* 等成立条件。

### 3.4 EN-10 `HARD_ERROR`（红线必改）：严格锁定拼写体系（Strict Dialect & Spelling Lock）

全篇必须锁定单一英文拼写体系，**默认使用 US English**；仅当目标期刊、客户品牌规范或英国/英联邦招标文件明确要求时，整体切换为 **UK English**。**在同一份文档内混用 US 与 UK 拼写判定为 `HARD_ERROR`。**

| 词例 | US English（默认） | UK English（按需锁定） |
|---|---|---|
| `-ize` / `-ise` | *analyze, optimize, standardize* | *analyse, optimise, standardise* |
| `-izing` / `-ising` | *standardizing* | *standardising* |
| 双写辅音 | *modeling, labeled, canceled* | *modelling, labelled, cancelled* |
| `-or` / `-our` | *color, behavior, favor* | *colour, behaviour, favour* |
| `-am` / `-amme` | *program* | *programme* |
| `-er` / `-re` | *center, meter, fiber* | *centre, metre, fibre* |

- **例外处理**：直接引文、专有机构名称（如 *World Health Organization*, *Department of Labour*）及已注册标准名称按原文保留，不受正文拼写锁定覆盖。

## 4 保护边界与停手纪律（Boundaries & Editing Discipline）

### 4.1 EN-11 `HARD_ERROR`（红线必改）：禁止误伤清单与术语稳定（Preserve-These Whitelist & Terminology Stability）

交叉引用 `CORE_EVIDENCE.md` `E-06`。编辑与去 AI 腔过程中，**严禁擅自改写**以下内容：

1. 法律法规、规范强制条文及合同责任边界（如 *shall*, *indemnify*, *force majeure*）。
2. 受访者、客户或文献的逐字原话引用。
3. 工程、数学、统计领域已定型的名词化与标准表述（如 *null hypothesis*, *compatibility*, *sustainability*, *robust regression*）。
4. 为消除歧义而刻意重复的专名与关键定义。

同时执行 **一词一义（one-term-one-concept）**：对同一实体、角色或动作保持全文术语稳定，禁止为“避免重复”无故同义轮换（如在同一份标书中把 *owner* 轮换为 *client / employer / developer*，或把 *verify* 轮换为 *validate / check / audit*）。若合同或标准体系区分 *verify*（核实符合规格）与 *validate*（确认满足用途），则必须严格按各自含义使用。

### 4.2 EN-12 `STYLE_PREF`（风格建议）：精简收尾与停手检查（Concise Closings & Stop-Editing Check）

1. **删除零信息收尾**：删去仅重复上文、未带来任何新判断、行动项或量化汇总的 *In summary,...* / *In conclusion,...* / *Overall,...* 结尾句。若长篇报告确需结论节，直接写出关键结论、限制条件与下一步决策项。
2. **停手原则（Stop-Editing Check）**：已经准确、清晰、符合英文习惯的句子直接保留。不要为了“让改稿痕迹更明显”而把顺畅的自然表达重新揉碎重写。

## 5 自动检查与人工复核分工（Lint Coverage & Human Review）

待 Batch 3 `scripts/writing_lint.py` 交付后，英文稿件按以下边界分工检查：

| 规则编号 | 严重度 | `writing_lint.py` 自动提示范围 | 必须人工 / Agent 语境判断 |
|---|---|---|---|
| `EN-01` | `WARNING` | 常见轻动词 + 名词化搭配词表 | 是否属于保留的学科名词化 |
| `EN-02` | `WARNING` | 句首高频机械过渡副词统计 | Topic → Stress 信息流是否顺畅 |
| `EN-03` | `WARNING` | 常见元话语与舞台报幕短语 | 路标句在长文中是否必要 |
| `EN-04` | `STYLE_PREF` | 被动语态密度提示（不报红线） | 语态是否服务于信息焦点与责任归属 |
| `EN-05` | `WARNING` | 句尾连续 `-ing` 分词与 `that` 主语提示 | 拆句后因果/条件语义是否守恒 |
| `EN-06` | `STYLE_PREF` | 连续 3+ 句长趋同与短句比例提示 | 是否自然可读（不设 CV/SD 硬阈值） |
| `EN-07` | `WARNING` | AI 套话词簇共现与密度提示 | 是否属于统计学/建筑学等专业本义 |
| `EN-08` | `WARNING` | 否定排比、*ranging from...to...*、*serves as* | 是否为真实对比或同一连续尺度 |
| `EN-09` | `WARNING` | 双重/三重堆叠限定词与夸大动词提示 | 动词强度是否匹配实际证据等级 |
| `EN-10` | `HARD_ERROR` | US/UK 拼写混用检测（排除引号与专名） | 确认目标期刊或客户规定的拼写体系 |
| `EN-11` | `HARD_ERROR` | 跨区术语变体提示与 `--diff` 不变量比对 | 法定条文、逐字引文与专业定型词保护 |
| `EN-12` | `STYLE_PREF` | 句首 *In summary / In conclusion / Overall* 提示 | 结尾是否提供新决策信息及是否该停手 |

## 6 参考锚点与实证边界（Anchors & Empirical References）

本规范依据以下公开风格指南与实证研究方向归纳；具体书目卷期、页码或仓库内完整文献表若需正式引用，须以原文献核验后写入：

- **写作指南与国际标准**：
  - Williams, J. M., & Bizup, J., *Style: Lessons in Clarity and Grace*（Characters & Actions、Old-to-New Cohesion、Nominalization 诊断）。
  - Pinker, S., *The Sense of Style*（Classic "Windowpane" Style、抑制过度元话语）。
  - *Nature* / *The Economist* 简明编辑原则（短句清晰、删除空泛修饰、直陈结论）。
  - ISO 24495-1（Plain Language 国际标准原则）。
- **实证文本计量锚点**：
  - `REINHART-STYLE-2025`：对齐 LLM 相对人类基线在名词化（`2.1×`）、GPT-4o 句尾现在分词分句（`5.3×`）与 `that` 从句主语（`2.6×`）上的过量倾向。
  - `GUDE-2026`：2025 年对齐模型将短句（1–15 tokens）占比压缩至 `1%–4%`，人类基线为 `32%–33%`。
  - `DESAIRE-2023`：人类与 LLM 学术写作在句法与表达特征上的早期实证对比研究。
  - `ZHENG-2026`：ICLR 人类审稿人对篇内句长标准差（SD）更高论文的一致偏好。
  - `OPACE-2026`：单一句长变异/离散度阈值在文本检出任务上效能不足的实证边界。
  - `JAKESCH-2023` 与 `CREANGA-2026`：刻意拉高生僻词比例或机械追求词汇多样性会带来反效果的实证依据。
