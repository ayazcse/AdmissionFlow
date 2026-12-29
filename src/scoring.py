from __future__ import annotations
import pandas as pd

def prioritise_enquiries(leads):
    out=leads.copy(); today=pd.Timestamp.now().normalize()
    due=pd.to_datetime(out.next_followup,errors="coerce")
    response=pd.to_numeric(out.first_response_mins,errors="coerce")
    scores=[]; reasons=[]
    for _,row in out.iterrows():
        score=0; why=[]
        if row.stage in ["Enrolled","Lost"]:
            why.append("Closed stage")
        else:
            d=pd.to_datetime(row.next_followup,errors="coerce")
            if pd.notna(d) and d.normalize()<today: score+=40; why.append("Follow-up overdue")
            elif pd.notna(d) and d.normalize()==today: score+=25; why.append("Follow-up due today")
            r=pd.to_numeric(pd.Series([row.first_response_mins]),errors="coerce").iloc[0]
            if pd.isna(r): score+=20; why.append("No response recorded")
            elif r>=1440: score+=25; why.append("First response exceeded 24h")
            elif r>=360: score+=12; why.append("First response exceeded 6h")
            if row.stage=="New": score+=10; why.append("New enquiry needs qualification")
            if int(row.touchpoints)==0: score+=10; why.append("No contact attempt recorded")
        scores.append(min(score,100)); reasons.append("; ".join(why) if why else "No urgent signal detected")
    out["priority_score"]=scores
    out["priority_band"]=pd.cut(out.priority_score,[-1,24,49,100],labels=["Low","Medium","High"]).astype(str)
    out["priority_reason"]=reasons
    out["recommended_action"]=out.priority_band.map({"High":"Review and contact promptly","Medium":"Confirm next action and due date","Low":"Continue planned follow-up"})
    return out.sort_values(["priority_score","created_at"],ascending=[False,True])
