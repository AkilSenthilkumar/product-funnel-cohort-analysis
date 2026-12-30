"""Deterministic synthetic product events. No real user data."""
import random
from datetime import date, timedelta
import pandas as pd
STEPS=["app_open","signup","profile_complete","first_action","purchase"]
def generate(n_users=18000, seed=7):
    rng=random.Random(seed); rows=[]; start=date(2026,1,1)
    for uid in range(1,n_users+1):
        signup=start+timedelta(days=rng.randint(0,170))
        platform=rng.choices(["android","ios","web"],[55,30,15])[0]
        channel=rng.choices(["organic","paid","referral","social"],[40,30,15,15])[0]
        variant=rng.choice(["control","treatment"])  # new onboarding experiment
        # treatment lifts activation; later cohorts retain slightly better
        p_signup=0.72; p_profile=0.78
        p_action=0.52 if variant=="control" else 0.60
        p_purchase=0.34
        reached=[True]
        for prob in [p_signup,p_profile,p_action,p_purchase]:
            reached.append(reached[-1] and rng.random()<prob)
        for step,ok in zip(STEPS,reached):
            if ok: rows.append((uid,signup.isoformat(),step,platform,channel,variant))
        if reached[3]:  # activated users may return on later days
            cohort_boost=(signup-start).days/170*0.08
            for d,p in [(1,0.42),(7,0.26+cohort_boost),(30,0.14+cohort_boost)]:
                if rng.random()<p:
                    rows.append((uid,(signup+timedelta(days=d)).isoformat(),"return_visit",platform,channel,variant))
    return pd.DataFrame(rows,columns=["user_id","event_date","event","platform","channel","variant"])
if __name__=="__main__":
    df=generate(); print(df.shape); print(df.event.value_counts())
