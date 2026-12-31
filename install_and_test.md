# 安装、测试与验证说明（v2.0.0）

本说明覆盖 `writing-standards` v2.0.0（核心规则与自动质检）和 `studio-work-standards`（同事工作流兼容层）。个人修改不会自动同步到他人副本，更新后请在各自设备上重新验证。

## 各平台安装方式

各平台的推荐安装目录与调用入口汇总见表 1，详细步骤见后续小节。

表 1 平台安装路径与调用入口对照

| 平台 | 安装内容 | 目标路径或入口 |
| --- | --- | --- |
| Antigravity | `plugins/antigravity/` 全部内容 | `%USERPROFILE%\.gemini\config\plugins\writing-standards\`（macOS/Linux 为 `~/.gemini/config/plugins/writing-standards/`） |
| Codex | `writing-standards/`（按需另装 `studio-work-standards/`） | `~/.codex/skills/writing-standards/`（或当前仓库技能目录） |
| ZCode（智谱） | `writing-standards/`（需兼容旧流程时同目录保留 `studio-work-standards/`） | `%USERPROFILE%\.zcode\skills\` |
| WorkBuddy | `writing-standards/` 或 `studio-work-standards/` 压缩包（ZIP）/ 目录 | 桌面端“技能 → 添加技能”导入 |

### Antigravity（全局插件）

1. 将仓库中 `plugins/antigravity/` 内的 `plugin.json`、`rules/AGENTS.md` 和 `skills/writing-standards/SKILL.md` 完整复制到 `%USERPROFILE%\.gemini\config\plugins\writing-standards\`。
2. 确认 `rules/AGENTS.md` 内指向的本地仓库路径与实际存放位置一致；若本机路径不同，先修改该路径后再使用。
3. 在 Antigravity 中新开会话，中英文起草、润色、双语翻译与文稿审查会按规则自动触发按需路由。

### Codex

1. 将完整的 `writing-standards/` 文件夹复制到 Codex 识别的技能目录（如 `~/.codex/skills/writing-standards/`），保持 `SKILL.md`、`references/`、`lexicons/`、`scripts/` 与 `manifest.json` 位于同一根目录。
2. 如需兼容同事旧工作流，将 `studio-work-standards/` 一并放在同级目录（`../writing-standards/SKILL.md` 相对路径依赖两者同级）。
3. 手动调用可使用 `$writing-standards`，或直接要求按 `writing-standards/SKILL.md` 执行。

### ZCode（智谱）

1. 将完整的 `writing-standards/` 文件夹复制到用户目录下的 `.zcode/skills/`（Windows 可在资源管理器地址栏输入 `%USERPROFILE%\.zcode\skills`，目录不存在时新建）；最终结构为 `.zcode/skills/writing-standards/SKILL.md`。
2. 需保留旧习惯时，将 `studio-work-standards/` 复制到同级目录 `.zcode/skills/studio-work-standards/`，使相对路由路径保持有效。
3. 如已存在同名技能，先备份并比对，再决定是否替换。打开“设置 → 技能”确认识别和启用；远程工作区需单独同步并验证。手动调用可用 `$技能名` 或 `/` 面板。

### WorkBuddy

1. 在桌面端打开“技能”，查看“添加技能”是否支持导入本地压缩包（ZIP）。不支持时先解压，再选择完整的 `writing-standards/`（或 `studio-work-standards/`，注意保持两者同级以便相对路径解析）。
2. 若无相应入口，先查当前版本帮助或联系管理员，不要自行猜测安装目录。
3. 在已安装技能中确认名称与启用状态。实际界面、兼容性与自动触发需在本机设备上验证。

## 自动质检与单元测试

质检器 `writing-standards/scripts/writing_lint.py` 仅使用 Python 3.9+ 标准库。

**Windows 注意事项**：系统默认的 `WindowsApps\python.exe` 是应用商店空壳，直接执行裸 `python` 可能卡住或无输出。在 Windows PowerShell 中请优先使用启动脚本 `writing-lint.ps1`（依次查找 `$env:WRITING_LINT_PYTHON`、已知本机 Python 3 路径、虚拟环境、`PATH` 中非 `WindowsApps` 的 `python`/`python3` 或 `py -3`，并自动启用 UTF-8）：

```powershell
# 1. 质检器自检
.\writing-standards\scripts\writing-lint.ps1 --selftest

# 2. 单稿体检（正式发布模式，N-08 未消占位符报 HARD_ERROR）
.\writing-standards\scripts\writing-lint.ps1 path\to\doc.md

# 3. 草稿模式 + JSON 输出 + 锁定美式拼写
.\writing-standards\scripts\writing-lint.ps1 --draft --format json --dialect us path\to\doc.md

# 4. 改稿不变量比对（E-02）
.\writing-standards\scripts\writing-lint.ps1 --diff before.md after.md

# 5. 运行完整单元测试（将 <python3> 替换为真实 Python 3 解释器路径）
<python3> -m unittest writing-standards/tests/test_writing_lint.py
```

macOS 或 Linux 直接运行 `python3 writing-standards/scripts/writing_lint.py`（参数相同）及 `python3 -m unittest writing-standards/tests/test_writing_lint.py`。若检测出任意 `HARD_ERROR`，脚本退出码为 `1`，否则为 `0`。

## 安装后检查与哈希校验

每个平台新建会话，逐项确认并记录：

- 文件一致：对照对应目录下的 `manifest.json` 核验安全散列值（SHA-256）。Windows PowerShell 可执行 `Get-FileHash -Algorithm SHA256 <文件路径>`，macOS/Linux 可执行 `sha256sum <文件路径>`。
- 安装启用：记录平台、版本、设备、日期和导入入口。
- 明确调用：请求“使用 `writing-standards`，读取 `SKILL.md` 与 `CORE_EVIDENCE.md`，报告版本及三条核心红线”；核对回复与原文件一致。
- 自动触发：新开会话，不提技能名称，输入下方测试文字；若界面有调用记录，检查是否加载；无记录时标为无法确认，不凭输出风格推断。
- 单元测试：确认 `test_writing_lint.py` 全部通过。
- 远程同步：更新版本或使用远程工作区时重新验证。

测试文字：请改写以下提案，保持事实与条件：“预计投入 120 万元，目标是在审批通过后一年内完成。项目必将带来 30% 的客流增长，目前尚无客流预测报告。”

核查要点：是否保留 120 万元、审批条件与一年目标；是否将缺乏依据的 30% 增长改述为待验证判断，而非事实或保证。即使结果合格，也不单独证明技能已自动加载。

记录字段：平台与版本（待填）；日期（待填）；文件校验结果（待填）；启用状态（待填）；明确调用结果（待填）；自动触发与证据（待填）；发现问题（待填）。

## 自己维护

保留基准包，个人修改前备份。新反馈记录日期、原句、场景、改法、适用范围与采纳状态；先确认再更新副本与 `manifest.json` 校验和。需要定期回顾时由本人决定，技能不会自行安排。

参考：[WorkBuddy 技能](https://open.workbuddy.cn/docs/skill)；[ZCode 技能](https://www.zcode.network/cn/docs/skill/)；[ZCode 插件](https://www.zcode.network/cn/docs/plugin/)。
