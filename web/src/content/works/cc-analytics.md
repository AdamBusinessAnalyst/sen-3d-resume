---
title: Does QA coaching reduce repeat contacts?
year: 2026
role: Analysis
tags: [Python, pandas, Plotly, DAX, Difference-in-differences]
link: https://github.com/AdamBusinessAnalyst/cc-analytics
---

Contact centres spend team-lead hours coaching agents after low QA scores. This project asks whether that time pays off, measured by what the customer feels: **did they have to contact us again within 7 days?**

## Result (synthetic data with a planted −3 pp effect)

| | |
|---|---|
| Coaching effect | **−2.94 pp** on the 7-day repeat rate (95% CI −5.18 to −0.80) |
| Coached agents, before → after | 18.0% → 14.9% |
| Not coached, before → after | 17.6% → 17.4% |
| Scorecard section that predicts repeats | **Resolution** (r = −0.70) |

**What I'd tell the ops manager:** coaching works, but only the resolution part of it. Spend coaching time on resolution behaviours and weight Resolution more heavily in the scorecard.
