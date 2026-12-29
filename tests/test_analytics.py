import pandas as pd
from src.analytics import build_funnel,build_quality_report
from src.scoring import prioritise_enquiries

def sample():
 return pd.DataFrame([{"id":1,"student_ref":"STU-1","created_at":"2026-01-01","course":"JEE","branch":"Kota","source":"Website","counsellor":"A","stage":"New","first_response_mins":None,"touchpoints":0,"next_followup":"2025-12-01","enrolled":0,"lost_reason":None},{"id":2,"student_ref":"STU-2","created_at":"2026-01-02","course":"NEET","branch":"Delhi","source":"Referral","counsellor":"B","stage":"Enrolled","first_response_mins":60,"touchpoints":3,"next_followup":None,"enrolled":1,"lost_reason":None}])

def test_funnel_counts_all_records():
 assert int(build_funnel(sample())["count"].sum())==2

def test_quality_report_passes_consistent_sample():
 q=pd.DataFrame(columns=["id","student_ref","category","priority","created_at","resolved_at","status","assigned_team"])
 assert (build_quality_report(sample(),q).status=="PASS").all()

def test_prioritisation_explains_high_attention():
 row=prioritise_enquiries(sample()).query("student_ref=='STU-1'").iloc[0]
 assert row.priority_band=="High"
 assert "No response recorded" in row.priority_reason
