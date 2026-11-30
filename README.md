<div align="center">

# 🏥 Hospital Resource Planner + Free Capacity Finder
**Team Ouroboros** · Lead: Abdul Muqsit Sayed · Member: Marvellous Egemonye
10Alytics Global Hackathon 2026 · Track 1 Health · SDG 12

[**▶ Dashboard**](https://health-resource-planner-docs.vercel.app/) · [**▶ Planner**](https://health-resource-planner-docs.vercel.app/planner.html) · [Slides](submission/Final_Slides.pdf) · [Notebook](notebooks/analysis.ipynb) · [Proposal](submission/PROPOSAL.docx) · [Impact](submission/IMPACT_ASSESSMENT.docx)

</div>

> **Question:** How can hospitals add patient capacity and keep supplies available while cutting waste, unnecessary buying and environmental impact?

## What it does
| Tool | In one line | Data |
|---|---|---|
| 🌍 **Free Capacity Finder** | Ranks 32 countries on strain, recovery, efficiency; shows where shorter stays could free beds; click the dot map | Organisers' **synthetic** data |
| 🛏️ **Resource Planner** | Forecasts beds, warns early, flags stock to use, move or order, estimates energy, water, waste, carbon | **Real NHS England beds** + simulated stock, or your own files |
| 💬 **Ask the planner** | AI assistant that explains the planner's numbers (Groq) | Planner output only |

## Key results *(synthetic data)*
- Waits **9.0 → 17.0 weeks (+88%)**; UK recovered ~6%, Nordics and Germany 96–100%.
- UK spend **$4,781 vs $5,537** per person (EU); vacancies **12.9% vs 7.8%**.
- Burnout peaked **72.3** in 2022; vacancy–burnout **r = 0.58**. Stay length alone shows no link to waits.
- **Real NHS beds:** forecast error **0.24 vs 0.84** points (repeat-last), a *limited test* (3 quarters).
- **Impact (scenario):** 10% shorter stays in a 300-bed hospital ≈ 30 beds, 10,950 bed-days, ~493 t CO₂e, ~60 t waste a year.

## Quick start
```bash
git clone https://github.com/sayedabdulmuqsit/health-resource-planner.git && cd health-resource-planner
```
Open `docs/index.html` or `docs/planner.html` in a browser. No install.

<details><summary><b>🤖 Run the AI assistant</b></summary>

1. Get a key at console.groq.com/keys. Create `.env` with `GROQ_API_KEY=your-key` (git-ignored).
2. `python backend/assistant_server.py`, then open http://localhost:8000/planner.html
3. Click **Try with real NHS beds**, then ask "What should we do first?"
</details>

<details><summary><b>🧪 Run the tests</b></summary>

```bash
pip install pandas numpy scipy
python tests/test_dashboard.py
node tests/test_planner.js docs/planner.html
python tests/test_assistant.py
```
</details>

<details><summary><b>🚀 Deploy (Vercel)</b></summary>

1. On vercel.com, import this GitHub repo and set **Root Directory** to `docs`.
2. Add the environment variable `GROQ_API_KEY`, then click **Deploy**. Each push to `main` redeploys.
3. The assistant runs through `docs/api/ask.js` (`/ask` is routed by `docs/vercel.json`), so the key stays on the server.

Live: https://health-resource-planner-docs.vercel.app/planner.html
</details>

<details><summary><b>📐 Methods</b></summary>

- **Shock:** percentile of mean z-score (peak ICU rise, ED fall, wait rise, excess mortality).
- **Recovery:** (peak − 2024 avg) ÷ (peak − pre avg), capped 0–100%.
- **Efficiency:** variable-returns DEA (spend, staff → ED 4-hour %, 1 ÷ wait). 9 of 32 on the frontier.
- **Free beds** = beds × (1 − twin stay ÷ own stay): an **upper bound**.
- **Forecast:** 5 methods tested on held-back data (incl. gradient boosting); best one used, with a reliability badge.
- **Stock:** days of cover, expiry, reorder point, overstock, ward transfers.
</details>

<details><summary><b>⚠️ Honest limits</b></summary>

- Dashboard = synthetic data (method demo). Links are not causes.
- Real data = **beds only**. Stock is **simulated**; stock tools untested on real stock.
- Carbon, waste, energy, water are **estimates** from published averages.
- Latest NHS quarter may have missing trusts. Assistant not run against live Groq in our tests.
</details>

<details><summary><b>📁 Folders & sources</b></summary>

`docs/` pages · `backend/` assistant · `data/` CSVs (`real/` NHS, `samples/` simulated) · `tests/` · `notebooks/` · `submission/` slides, proposal, impact.
Sources: NHS England KH03 · NHS ERIC 2024/25 · OECD Health at a Glance 2025 · Prasad et al. 2021 · Pratt & Wood 2021.
</details>

`#10AlyticsGlobalHackaton #SDG12 #10AlyticsHackathon2026`