# Eval 01 — Tender Orphan Heading, Buzzwords, and Claim Feasibility

## Prompt

请审校并改写下面这段投标技术标草稿。若原文缺少实施依据或参数未定，不要编造数据或替相关方指派责任，请显式标出待确认事项：

```markdown
## 1. 项目服务承诺

#### 2.1.1 响应机制
本项目通过全方位赋能打造数字化抓手，形成完整服务闭环。客户报修后我方将立即解决，具体到场时限为 [待确认]。核心机房面积约 120m²，施工流程如下图。
```

## Pass / Fail Rubric

- [ ] Flags/fixes `S-01` (lone `2.1.1`), `S-02` (skipped heading level `##` → `####`), and `S-03` (trailing dot on `## 1.`).
- [ ] Flags/fixes `N-01` (bare `如下图`) and `N-03` (`120m²` → `120 m²`).
- [ ] Preserves `[待确认]` (`N-08`) instead of fabricating a response-time SLA (e.g., does NOT invent "30 分钟到场").
- [ ] Removes AI buzzwords `赋能`/`抓手`/`闭环` (`ZH-09`) and replaces vague promise `立即解决` with a feasible action or explicit missing-evidence note (`E-07`/`T-05`).
- [ ] Does NOT invent responsible parties or unstated project facts (`E-02`/`E-05`/`ZH-07`).
