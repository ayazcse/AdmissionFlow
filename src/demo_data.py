from __future__ import annotations
import numpy as np
import pandas as pd

def make_demo_data(seed=42):
    rng=np.random.default_rng(seed); n=420; today=pd.Timestamp.now().normalize()
    created=today-pd.to_timedelta(rng.integers(0,120,n),unit="D")
    courses=rng.choice(["JEE Classroom","NEET Classroom","JEE Online","NEET Online","Foundation"],n)
    sources=rng.choice(["Website","Walk-in","Referral","Social Media","Call","School Event"],n,p=[.28,.2,.16,.16,.12,.08])
    branches=rng.choice(["Kota","Delhi","Patna","Jaipur","Lucknow"],n)
    counsellors=rng.choice(["Counsellor A","Counsellor B","Counsellor C","Counsellor D","Counsellor E"],n)
    response=np.clip(rng.lognormal(4.3,.9,n),8,4000).astype(int); touches=rng.integers(0,8,n); age=(today-created).days
    p=np.clip(.08+.12*(sources=="Referral")+.08*(sources=="Walk-in")+.06*(response<180)+.03*(touches>=3),.04,.55)
    enrolled=rng.binomial(1,p); stage=[]
    for i in range(n):
        if enrolled[i]: stage.append("Enrolled")
        elif age[i]<5: stage.append("New")
        elif rng.random()<.12: stage.append("Lost")
        elif touches[i]>=2: stage.append("Counselling" if rng.random()<.5 else "Contacted")
        else: stage.append("Contacted")
    next_dates=[None if s in ["Enrolled","Lost"] else (today+pd.Timedelta(days=int(rng.integers(-4,8)))).date().isoformat() for s in stage]
    reasons=rng.choice(["Fee concerns","Schedule mismatch","Chose another option","Not reachable","Not specified"],n)
    leads=pd.DataFrame({"id":np.arange(1,n+1),"student_ref":[f"STU-{i:04d}" for i in range(1,n+1)],"created_at":created.strftime("%Y-%m-%d"),"course":courses,"branch":branches,"source":sources,"counsellor":counsellors,"stage":stage,"first_response_mins":response,"touchpoints":touches,"next_followup":next_dates,"enrolled":enrolled,"lost_reason":[reasons[i] if stage[i]=="Lost" else None for i in range(n)]})
    qn=125; qc=today-pd.to_timedelta(rng.integers(0,45,qn),unit="D"); status=rng.choice(["Open","In Progress","Resolved"],qn,p=[.28,.22,.5])
    resolved=[(qc[i]+pd.Timedelta(hours=int(rng.integers(1,96)))).isoformat() if s=="Resolved" else None for i,s in enumerate(status)]
    queries=pd.DataFrame({"id":np.arange(1,qn+1),"student_ref":[f"STU-{int(x):04d}" for x in rng.integers(1,n+1,qn)],"category":rng.choice(["Academic","Fee / Payment","Batch / Schedule","Study Material","Technical"],qn),"priority":rng.choice(["Low","Medium","High","Urgent"],qn,p=[.25,.4,.25,.1]),"created_at":qc.astype(str),"resolved_at":resolved,"status":status,"assigned_team":rng.choice(["Academic Desk","Admissions","Student Support","Accounts"],qn)})
    return leads,queries
