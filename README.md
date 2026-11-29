# Hospital Resource Planner and Free Capacity Finder

**10Alytics Global Hackathon 2026 · Track 1 Health · SDG 12 (Responsible Consumption and Production)**
Team: Ouroboros · Team lead: Abdul Muqsit Sayed

> How can healthcare providers increase patient capacity and improve the availability of essential medical supplies while reducing resource wastage, unnecessary procurement, and the environmental impact of healthcare operations?

## What we built
| Part | What it does | Data | File |
|---|---|---|---|
| **Free Capacity Finder** (dashboard) | Ranks 32 countries on strain, recovery and efficiency; finds where shorter hospital stays could free beds; estimates waste, carbon and procurement scale | Organisers' **synthetic** dataset | `docs/index.html` |
| **Hospital Resource Planner** | Forecasts bed occupancy, warns before beds run short, flags stock to use, move or order, estimates electricity, water, waste and carbon | **Real NHS England beds** (KH03) + simulated stock; or your own files | `docs/planner.html` |
| **Ask the planner** | AI assistant that explains the planner's numbers (Groq) | Planner output only | `backend/assistant_server.py` |
| **Notebook** | Re-runs the analysis from the CSVs | Synthetic dataset | `notebooks/analysis.ipynb` |

Live pages (GitHub Pages): `https://sayedabdulmuqsit.github.io/health-resource-planner/` (dashboard) and `.../planner.html`.
The assistant needs the local server (below); the published pages do not include it.

## Main findings (synthetic data, every figure recomputed in the notebook and tests)
- ICU occupancy peaked at **84.4%** in 2021 Q1 (about 72% before). ED 4-hour performance fell furthest in **2022 Q3 (64.6%)**, after the acute phase.
- Elective waits rose from **9.0 to 17.0 weeks (+88%)**; by country +19% to +220%. Sweden, Norway, Denmark, Finland and Germany recovered almost fully; the UK recovered about 6%.
- UK spend was **$4,781 per person vs $5,537** for EU members; UK vacancies **12.9% vs 7.8%**.
- Burnout rose from 58.1 (2018) to **72.3 (2022)**; vacancy and burnout correlate at **r = 0.58**.
- Spend and staff explain only **22%** of the variation in waits. Hospital stay alone shows **no useful link to waits** (R² about 0.005), so shorter stays are a way to free beds, not a proven way to cut waits.
- **Recommendation:** fix staff vacancies first where waits have not recovered (the UK); test shorter stays to free beds before building new ones.

## Real-data result (planner)
On NHS England general and acute beds (14 quarters, Q1 2023-24 to Q2 2026-27) the best method had an error of **0.24 points vs 0.84** for repeating the last value. Only **3 quarters** were held back, so the planner labels this a **limited test**. Barts Health trust data also loads (error 2.25 vs 3.45).

## Run it
```bash
git clone https://github.com/sayedabdulmuqsit/health-resource-planner.git
cd health-resource-planner
```
1. **Dashboard / planner (no install):** open `docs/index.html` or `docs/planner.html` in a browser. Excel upload needs internet (SheetJS from a CDN); CSV works offline.
2. **With the AI assistant:** get a key at console.groq.com/keys, create a file `.env` containing `GROQ_API_KEY=your-key` (it is git-ignored), then
   `python backend/assistant_server.py` and open http://localhost:8000/planner.html. Default model `llama-3.3-70b-versatile`; set `GROQ_MODEL` if Groq renames it.
3. **Tests:**
   `pip install pandas numpy scipy` then `python tests/test_dashboard.py` (needs Node), `node tests/test_planner.js docs/planner.html`, `python tests/test_assistant.py`.
4. **Notebook:** `pip install jupyter scipy`, then open `notebooks/analysis.ipynb`.

## Deploy (GitHub Pages)
Repo Settings, Pages, Source: **Deploy from a branch**, Branch **main**, Folder **/docs**. Pages is static, so the dashboard and planner work; the assistant runs locally only.

## Folders
`docs/` web pages · `backend/` assistant server · `data/` organisers' CSVs · `data/real/` NHS beds · `data/samples/` simulated bed and stock files · `tests/` · `notebooks/` · `submission/` final slides, proposal, impact assessment.

## Methods (short)
- **Absorbed shock:** percentile of the mean z-score of peak ICU rise, peak ED fall, peak wait rise and excess mortality, 2020 Q2 to 2022 Q4.
- **Recovered:** (peak − 2024 average) ÷ (peak − pre-pandemic average), capped 0 to 100%, averaged over ICU, ED, waits, then ranked.
- **Efficient:** variable-returns DEA over 32 countries. Inputs: spend per person, doctors + nurses per 1,000. Outputs: ED 4-hour %, 1 ÷ wait (2023 to 2024). 9 of 32 are on the frontier.
- **Resilience:** mean of the three ranks; 90% range from 150 bootstraps. DEA and bootstrap are statistics, not machine learning.
- **Free beds** = beds per 1,000 × population × (1 − twin stay ÷ own stay). An **upper bound**.
- **Planner forecast:** five methods tested on held-back data (repeat last, same period last cycle, Holt, Holt-Winters, gradient boosting). The best is used, and the page shows every method's error and a reliability badge. Gradient boosting needs long series, so it rarely wins on 14 quarters.
- **Supplies:** days of cover, Expiring (on hand > daily use × days to expiry), Reorder now (cover < lead time), Overstocked, suggested order = daily use × (lead + safety days) − on hand, and ward-to-ward transfers.

## Impact assessment (scenario estimates)
A hospital with 300 occupied beds that cuts stays by 10% frees **30 beds = 10,950 bed-days a year**, about **493 t CO₂e** and **60 t solid waste** avoided (45 kg CO₂e and 5.5 kg waste per bed-day, Prasad et al. 2021, a US hospital). Electricity and water use NHS ERIC median use per bed-day. Full detail: `submission/IMPACT_ASSESSMENT.docx`.

## Honest limits
- The dashboard runs on **synthetic** data: findings show the method, not real systems. Links are not causes.
- Real data covers **beds only**. Supplies are **simulated**: no real hospital stock file was available, so the stock tools are untested on real stock.
- Waste, carbon, electricity and water are **estimates** from published averages, not measurements. The planner's electricity (67 kWh) and water (827 L) per bed-day are NHS acute-trust medians (ERIC 2024/25 site data divided by KH03 bed-days): whole-trust use shared over beds, not meter readings and not guaranteed savings.
- The latest NHS quarter (2026 Q2 to Q3 file) may have trusts missing; treat the last point with care.
- The Groq assistant was tested with a fake server and has not been run against the live API in our tests.
- Free beds ignore case mix, staffing and urgency.

## Sources
NHS England bed availability and occupancy (KH03) · NHS ERIC 2024/25 · OECD Health at a Glance 2025 (medical goods 18%, inpatient 28% of spend) · Prasad et al. 2021 (carbon and waste per bed-day) · Pratt and Wood 2021, Bain et al. 2010 (safe occupancy).

Hashtags: #10AlyticsGlobalHackaton #SDG12 #10AlyticsHackathon2026
