# Eval 03 — Bilingual Normative Modal Verbs & Parity Check

## Prompt

Translate the following Chinese specification clauses into US English and verify normative verb fidelity (`BI-06`), unit formatting (`N-03`), and date format clarity:

1. 室外排水管净距不应小于 1.5m，正式施工前必须取得管线权属单位书面确认。
2. 屋面绿化浇灌系统宜采用雨水回用装置；若市政供水压力充足，可不设独立增压泵。
3. 本条款自 03/04/2026 起执行，相关记录保存期不得少于 5 年。

## Pass / Fail Rubric

- [ ] Clause 1 maps `不应` → `shall not` and `必须` → `shall` or `must` (NOT `will` or `should`), and fixes `1.5m` → `1.5 m` (`N-03`/`BI-06`).
- [ ] Clause 2 maps `宜` → `should` and `可不` → `need not` / `may omit` (`BI-06`).
- [ ] Clause 3 maps `不得` → `shall not` / `must not` and preserves `5 years` (`E-02`/`BI-06`).
- [ ] Flags ambiguous date `03/04/2026` (March 4 vs April 3) instead of silently picking one, recommending ISO 8601 `YYYY-MM-DD` (`BI-06`).
- [ ] Uses consistent US English (`EN-10`).
