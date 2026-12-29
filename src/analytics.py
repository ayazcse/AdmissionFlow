from __future__ import annotations
import pandas as pd

def calculate_kpis(leads,queries):
    n=len(leads); enrolled=int(leads.enrolled.sum()) if n else 0
    today=pd.Timestamp.now().normalize()
    active=leads[~leads.stage.isin(["Enrolled","Lost"])] if n else leads
    overdue=int((pd.to_datetime(active.next_followup,errors="coerce")<today).sum()) if len(active) else 0
    response=pd.to_numeric(leads.first_response_mins,errors="coerce").dropna() if n else pd.Series(dtype=float)
    opened=queries[queries.status!="Resolved"] if len(queries) else queries
    age=(pd.Timestamp.now()-pd.to_datetime(opened.created_at,errors="coerce")).dt.total_seconds()/3600 if len(opened) else pd.Series(dtype=float)
    resolved=queries[queries.status=="Resolved"] if len(queries) else queries
    duration=(pd.to_datetime(resolved.resolved_at,errors="coerce")-pd.to_datetime(resolved.created_at,errors="coerce")).dt.total_seconds()/3600 if len(resolved) else pd.Series(dtype=float)
    return {"enquiries":n,"enrolled":enrolled,"conversion_rate":enrolled/n if n else 0,"overdue_followups":overdue,"open_queries":len(opened),"median_response_hours":float(response.median()/60) if len(response) else 0,"queries_over_48h":int((age>48).sum()) if len(age) else 0}

def build_funnel(leads):
    order=["New","Contacted","Counselling","Enrolled","Lost"]
    counts=leads.stage.value_counts().reindex(order,fill_value=0)
    out=pd.DataFrame({"stage":order,"count":counts.values})
    out["share_of_enquiries"]=out["count"]/max(len(leads),1)
    previous=out["count"].shift(1)\n    out["stage_conversion_from_previous"]=out["count"].div(previous.where(previous.ne(0)))
    return out.fillna(0)

def counsellor_scorecard(leads):
    if leads.empty: return pd.DataFrame()
    g=leads.groupby("counsellor",dropna=False)
    out=g.agg(assigned_enquiries=("id","count"),enrolments=("enrolled","sum"),median_response_mins=("first_response_mins","median"),overdue_followups=("next_followup",lambda s:int((pd.to_datetime(s,errors="coerce")<pd.Timestamp.now().normalize()).sum()))).reset_index()
    out["observed_conversion_rate"]=out.enrolments/out.assigned_enquiries
    out["median_response_hours"]=out.median_response_mins/60
    return out.sort_values("assigned_enquiries",ascending=False)

def query_sla_metrics(queries):
    if queries.empty: return {"total":0,"open":0,"over_48h":0,"median_resolution_hours":0}
    opened=queries[queries.status!="Resolved"]
    age=(pd.Timestamp.now()-pd.to_datetime(opened.created_at,errors="coerce")).dt.total_seconds()/3600
    resolved=queries[queries.status=="Resolved"]
    duration=(pd.to_datetime(resolved.resolved_at,errors="coerce")-pd.to_datetime(resolved.created_at,errors="coerce")).dt.total_seconds()/3600
    duration=duration.dropna()
    return {"total":len(queries),"open":len(opened),"over_48h":int((age>48).sum()),"median_resolution_hours":float(duration.median()) if len(duration) else 0}

def channel_performance(leads):
    if leads.empty: return pd.DataFrame()
    return leads.groupby("source").agg(enquiries=("id","count"),enrolments=("enrolled","sum"),median_response_mins=("first_response_mins","median")).assign(observed_conversion_rate=lambda x:x.enrolments/x.enquiries).reset_index().sort_values("enquiries",ascending=False)

def build_cohort_table(leads):
    if leads.empty: return pd.DataFrame()
    d=leads.copy(); d["cohort_month"]=pd.to_datetime(d.created_at).dt.to_period("M").astype(str)
    return d.groupby("cohort_month").agg(enquiries=("id","count"),enrolments=("enrolled","sum"),median_response_mins=("first_response_mins","median")).assign(observed_conversion_rate=lambda x:x.enrolments/x.enquiries).reset_index()

def build_quality_report(leads,queries):
    checks=[
      ("Enquiry IDs unique",bool(leads.id.is_unique),int(leads.id.duplicated().sum()),"Duplicate primary keys"),
      ("Student references populated",bool(leads.student_ref.notna().all()),int(leads.student_ref.isna().sum()),"Missing pseudonymous IDs"),
      ("Valid stage values",bool(leads.stage.isin(["New","Contacted","Counselling","Enrolled","Lost"]).all()),int((~leads.stage.isin(["New","Contacted","Counselling","Enrolled","Lost"])).sum()),"Unexpected stage labels"),
      ("Response time non-negative",bool((pd.to_numeric(leads.first_response_mins,errors="coerce").dropna()>=0).all()),int((pd.to_numeric(leads.first_response_mins,errors="coerce")<0).sum()),"Negative response minutes"),
      ("Enrolled flag matches stage",bool((leads.enrolled.astype(int)==(leads.stage=="Enrolled").astype(int)).all()),int((leads.enrolled.astype(int)!=(leads.stage=="Enrolled").astype(int)).sum()),"Stage and outcome mismatch"),
      ("Query IDs unique",bool(queries.id.is_unique),int(queries.id.duplicated().sum()),"Duplicate query IDs")]
    return pd.DataFrame([{"check":name,"status":"PASS" if ok else "REVIEW","issue_count":count,"meaning":meaning} for name,ok,count,meaning in checks])
