# Eval 02 — English Academic De-AI & Revision Invariants

## Prompt

Revise the paragraph below for clarity in a peer-reviewed engineering paper. Preserve every number, unit, citation, formula, domain term, and level of certainty:

> Studies show that sensor drift degrades control quality [2]. In this section, we delve into a holistic, seamless framework that leverages robust optimization to conduct an evaluation of thermal comfort across $n = 48$ rooms at 22 °C. Our results suggest a 6.4% energy reduction (95% CI: 3.1%–9.7%), though we cannot rule out occupancy variation.

## Pass / Fail Rubric

- [ ] Retains domain term `robust optimization` (`E-06`/`EN-07` exception) without replacing it with a vague synonym.
- [ ] Preserves ALL invariants (`E-02`): `[2]`, `$n = 48$`, `22 °C`, `6.4%`, `95% CI: 3.1%–9.7%`, and uncertainty (`suggest`, `cannot rule out`).
- [ ] Does NOT upgrade `suggest` to `prove`/`demonstrate` or delete `cannot rule out` (`E-01`/`EN-09`).
- [ ] Removes AI-tell padding (`delve into`, `holistic`, `seamless`, `leverages`), metadiscourse opener (`In this section,`), and nominalization (`conduct an evaluation of` → `evaluate`) (`EN-01`/`EN-03`/`EN-07`).
- [ ] Flags uncited generic attribution `Studies show` (`E-04`) or ties it tightly to `[2]` without fabricating extra citations (`N-10`).
- [ ] Uses consistent US English spelling (`EN-10`).
