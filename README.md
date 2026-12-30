# Business & Financial Performance — Advanced

**Originals:** [Business_Performance_Analysis](https://github.com/Vijay-immortal/Business_Performance_Analysis) and [Fanacial-Performance-Dashboard](https://github.com/Vijay-immortal/Fanacial-Performance-Dashboard) (Power BI financial sample).
**This version** builds the FP&A analytical layer: budget-vs-actual variance by segment, margin trend, discount-band profitability, and anomaly detection — in SQL + Python, reproducible.

> ⚠️ Data is **seeded synthetic** monthly P&L (4,800 rows: 60 months × 4 segments × 5 countries × 4 products, 2021–2025) from `src/run.py`. Not a real company.

## Results (computed, synthetic data)
- Revenue grows 271k (2021) → 372k (2025) in generator units; gross margin ~34%, operating margin ~7% in 2025.
- Every segment runs **below budget** (−3.5% to −4.1% cumulative variance) — a planning-bias signal worth flagging, not hiding.
- **Discount bands:** <10% discount → 19.72% operating margin; 20–30% → 6.85%; **30%+ → −10.78%** (loss-making).
- Anomaly detector (rolling-median residual, robust z) flags Dec-2024 revenue collapse (18,963 vs 29,003 budget, z=−6.65) — the injected shock month, correctly caught with no false positives at |z|>3.5.

## Run
```bash
pip install -r requirements.txt && python src/run.py && python -m pytest tests -q
```
## Limitations
Synthetic seasonality/growth; discount–margin link is structural in the generator. Real version: variance bridge (price/volume/mix), rolling forecast, working-capital metrics.
## Recruiter talking points
Variance framing for leadership; robust anomaly detection vs naive thresholds; discount guardrails tied to margin, not revenue.

## Update 2026-12-30: variance by year x segment
Added `outputs/variance_by_year_segment.csv`. Every segment is below budget in every year 2021-2025; 2024 is the worst year across all segments (-5.25% to -6.06%, driven by the Dec-2024 anomaly month), while 2025 recovers to -2.17% to -3.77% but still below budget. The persistent below-budget pattern points to planning bias, not one bad quarter.
