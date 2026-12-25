"""Advanced business/financial performance: budget variance, margin bridge,
discount-band profitability, anomaly detection. Seeded synthetic P&L, labelled."""
import json, numpy as np, pandas as pd, duckdb
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; rng=np.random.default_rng(23)
months=pd.period_range("2021-01","2025-12",freq="M").to_timestamp()
segments=["Enterprise","Mid-Market","SMB","Public Sector"]; countries=["India","UAE","Singapore","Germany","USA"]
products=["Core Platform","Analytics Add-on","Support Plan","Implementation"]
rows=[]
for mi,m in enumerate(months):
    growth=1+0.008*mi; season=1+0.12*np.sin(2*np.pi*(m.month-1)/12)
    for s in segments:
        for c in countries:
            for p in products:
                base={"Enterprise":900,"Mid-Market":520,"SMB":260,"Public Sector":430}[s]
                base*= {"Core Platform":1.0,"Analytics Add-on":.45,"Support Plan":.3,"Implementation":.38}[p]
                budget=base*growth*season*rng.normal(1,.04)
                actual=budget*rng.normal(0.97,.09)
                if mi==47: actual*=0.68  # injected anomaly month
                disc=np.clip(rng.beta(2,7),0,.55)
                cogs=actual/(1-disc)*rng.normal(.50,.03); opex=actual*rng.normal(.27,.03)
                rows.append((m,s,c,p,round(budget,1),round(actual,1),round(disc,3),round(cogs,1),round(opex,1)))
df=pd.DataFrame(rows,columns=["month","segment","country","product","budget_revenue","revenue","discount","cogs","opex"])
df["gross_profit"]=df.revenue-df.cogs; df["operating_profit"]=df.gross_profit-df.opex
df.to_csv(ROOT/"data/monthly_pl_synthetic.csv",index=False)
con=duckdb.connect(); con.register("pl",df)
variance=con.execute("""SELECT segment, ROUND(SUM(budget_revenue),0) budget, ROUND(SUM(revenue),0) actual,
 ROUND(100*(SUM(revenue)-SUM(budget_revenue))/SUM(budget_revenue),2) variance_pct,
 ROUND(100*SUM(operating_profit)/SUM(revenue),2) op_margin_pct FROM pl GROUP BY 1 ORDER BY actual DESC""").fetchdf()
yearly=con.execute("""SELECT EXTRACT(year FROM month) yr, ROUND(SUM(revenue),0) revenue,
 ROUND(100*SUM(gross_profit)/SUM(revenue),2) gross_margin_pct,
 ROUND(100*SUM(operating_profit)/SUM(revenue),2) op_margin_pct FROM pl GROUP BY 1 ORDER BY 1""").fetchdf()
disc=con.execute("""SELECT CASE WHEN discount<.1 THEN '<10%' WHEN discount<.2 THEN '10-20%'
 WHEN discount<.3 THEN '20-30%' ELSE '30%+' END band, COUNT(*) rows_n,
 ROUND(100*SUM(operating_profit)/SUM(revenue),2) op_margin_pct FROM pl GROUP BY 1 ORDER BY MIN(discount)""").fetchdf()
monthly=con.execute("""SELECT month, SUM(revenue) revenue, SUM(budget_revenue) budget FROM pl GROUP BY 1 ORDER BY 1""").fetchdf()
for n,t in [("variance_by_segment",variance),("yearly",yearly),("discount_bands",disc),("monthly",monthly)]:
    t.to_csv(ROOT/f"outputs/{n}.csv",index=False)
# anomaly: revenue vs 6m rolling median residual z-score
monthly["resid"]=monthly.revenue-monthly.revenue.rolling(6,center=True).median()
monthly["z"]=(monthly.resid-monthly.resid.median())/(1.4826*(monthly.resid-monthly.resid.median()).abs().median())
anoms=monthly[monthly.z.abs()>3.5][["month","revenue","budget","z"]].copy()
anoms["month"]=anoms.month.astype(str); anoms.to_csv(ROOT/"outputs/anomalies.csv",index=False)
plt.figure(figsize=(9,4)); plt.plot(monthly.month,monthly.revenue,label="actual"); plt.plot(monthly.month,monthly.budget,label="budget")
plt.legend(); plt.title("Revenue vs budget (synthetic)"); plt.tight_layout()
plt.savefig(ROOT/"charts/revenue_vs_budget.png",dpi=150); plt.close()
summary={"data":"SEEDED SYNTHETIC monthly P&L (not a real company)","rows":int(len(df)),
 "variance_by_segment":variance.to_dict("records"),"yearly":yearly.to_dict("records"),
 "discount_bands":disc.to_dict("records"),"anomalies_flagged":anoms.round(2).to_dict("records")}
(ROOT/"outputs/summary.json").write_text(json.dumps(summary,indent=2,default=str))
print(json.dumps(summary,indent=2,default=str))
