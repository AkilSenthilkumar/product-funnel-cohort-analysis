import pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from generate_events import generate
from analysis import funnel, cohort_retention, ab_test
BASE=pathlib.Path(__file__).resolve().parents[1]
def main():
    df=generate(); out=BASE/"outputs"; out.mkdir(exist_ok=True)
    df.head(1000).to_csv(out/"events_sample.csv",index=False)
    f=funnel(df); f.to_csv(out/"funnel.csv",index=False); print(f)
    c=cohort_retention(df); c.to_csv(out/"cohort_retention.csv",index=False); print(c.tail())
    ab=ab_test(df); print(ab)
    seg=df[df.event=="first_action"].groupby("platform")["user_id"].nunique()
    leak=f.iloc[1:].sort_values("drop_off_users",ascending=False).iloc[0]
    lines=["# Insights (synthetic data)","",
      f"- Biggest leak: {leak['step']} loses {int(leak['drop_off_users']):,} users ({leak['step_conversion_pct']}% step conversion). Fix this step before buying more traffic.",
      f"- Overall app_open -> purchase conversion: {f.iloc[-1]['overall_conversion_pct']}%.",
      f"- A/B onboarding: control {ab['control_rate_pct']}% vs treatment {ab['treatment_rate_pct']}% activation "
      f"(+{ab['lift_pp']} pp, 95% CI {ab['ci95_low_pp']} to {ab['ci95_high_pp']}, p={ab['p_value']}). Recommendation: **{ab['recommendation']}**, after checking purchase guardrail.",
      f"- Latest cohort D7 retention {c.iloc[-1]['d7_retention_pct']}% vs earliest {c.iloc[0]['d7_retention_pct']}%; D30 is the weak point — invest in week-2/3 habit loops.",
      "","> Synthetic events generated in src/generate_events.py (seed 7). Method demonstration only."]
    (out/"insights.md").write_text("\n".join(lines)+"\n")
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.figure(figsize=(8,4)); plt.barh(f.step[::-1],f.users[::-1]); plt.xlabel("Users")
    plt.title("Activation funnel (synthetic)"); plt.tight_layout(); plt.savefig(out/"funnel.png",dpi=150); plt.close()
    plt.figure(figsize=(10,4))
    for col in ["d1_retention_pct","d7_retention_pct","d30_retention_pct"]: plt.plot(c.cohort_week,c[col],marker="o",label=col)
    plt.xticks(rotation=45,ha="right"); plt.ylabel("Retention %"); plt.legend(); plt.title("Cohort retention by week (synthetic)")
    plt.tight_layout(); plt.savefig(out/"cohort_retention.png",dpi=150); plt.close()
    print("Wrote",out)
if __name__=="__main__": main()
