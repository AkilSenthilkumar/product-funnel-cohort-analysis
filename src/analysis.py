"""Funnel, cohort and A/B analysis functions (pure, unit-tested)."""
import math
import pandas as pd
STEPS=["app_open","signup","profile_complete","first_action","purchase"]
def funnel(df):
    counts={s:df.loc[df.event==s,"user_id"].nunique() for s in STEPS}
    rows=[]; first=counts[STEPS[0]]
    for i,s in enumerate(STEPS):
        prev=counts[STEPS[i-1]] if i else counts[s]
        rows.append({"step":s,"users":counts[s],
          "step_conversion_pct":round(100*counts[s]/prev,1) if prev else 0,
          "overall_conversion_pct":round(100*counts[s]/first,1) if first else 0,
          "drop_off_users":prev-counts[s] if i else 0})
    return pd.DataFrame(rows)
def cohort_retention(df):
    act=df[df.event=="first_action"][["user_id","event_date"]].rename(columns={"event_date":"cohort_date"})
    act["cohort_date"]=pd.to_datetime(act["cohort_date"])
    act["cohort_week"]=act["cohort_date"].dt.to_period("W").apply(lambda r:r.start_time.date().isoformat())
    ret=df[df.event=="return_visit"][["user_id","event_date"]].copy()
    ret["event_date"]=pd.to_datetime(ret["event_date"])
    m=act.merge(ret,on="user_id",how="left")
    m["days"]=(m["event_date"]-m["cohort_date"]).dt.days
    out=[]
    for week,g in m.groupby("cohort_week"):
        base=g["user_id"].nunique(); row={"cohort_week":week,"activated_users":base}
        for d in [1,7,30]:
            row[f"d{d}_retention_pct"]=round(100*g.loc[g.days==d,"user_id"].nunique()/base,1) if base else 0
        out.append(row)
    return pd.DataFrame(out).sort_values("cohort_week")
def ab_test(df, step_from="profile_complete", step_to="first_action"):
    """Two-proportion z-test for activation lift, treatment vs control."""
    res={}
    for v in ["control","treatment"]:
        sub=df[df.variant==v]
        n=sub.loc[sub.event==step_from,"user_id"].nunique()
        x=sub.loc[sub.event==step_to,"user_id"].nunique()
        res[v]=(x,n,x/n if n else 0)
    (x1,n1,p1),(x2,n2,p2)=res["control"],res["treatment"]
    pooled=(x1+x2)/(n1+n2); se=math.sqrt(pooled*(1-pooled)*(1/n1+1/n2))
    z=(p2-p1)/se if se else 0.0
    p_value=math.erfc(abs(z)/math.sqrt(2))
    se_diff=math.sqrt(p1*(1-p1)/n1+p2*(1-p2)/n2)
    return {"control_rate_pct":round(100*p1,2),"treatment_rate_pct":round(100*p2,2),
      "lift_pp":round(100*(p2-p1),2),"relative_lift_pct":round(100*(p2-p1)/p1,1) if p1 else 0,
      "ci95_low_pp":round(100*((p2-p1)-1.96*se_diff),2),"ci95_high_pp":round(100*((p2-p1)+1.96*se_diff),2),
      "z":round(z,2),"p_value":round(p_value,4),
      "recommendation":"SHIP" if p_value<0.05 and p2>p1 else "DO NOT SHIP YET"}
