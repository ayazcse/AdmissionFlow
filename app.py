from __future__ import annotations
from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st
from src.analytics import build_cohort_table, build_funnel, build_quality_report, calculate_kpis, channel_performance, counsellor_scorecard, query_sla_metrics
from src.scoring import prioritise_enquiries

ROOT=Path(__file__).parent
DB=ROOT/"data"/"admissionflow_v2.db"
DB.parent.mkdir(exist_ok=True)
st.set_page_config(page_title="AdmissionFlow | Decision Intelligence",page_icon="◈",layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}.stApp{background:#f5f7fb;color:#17263d}
[data-testid="stSidebar"]{background:#14243b}[data-testid="stSidebar"] *{color:#edf3fa}
.block-container{max-width:1480px;padding-top:1.5rem;padding-bottom:3rem}
h1,h2,h3{font-family:'Manrope',sans-serif;letter-spacing:-.035em;color:#17263d}
.hero{background:linear-gradient(115deg,#14243b,#1d5364);padding:28px 32px;border-radius:18px;color:white;margin-bottom:20px}
.hero h1{color:white;font-size:2.15rem;margin:0}.hero p{color:#d7e5ed;margin:.35rem 0 0}
.kpi{background:white;border:1px solid #e5ebf2;border-radius:14px;padding:16px 18px;min-height:106px}
.kpi-label{color:#65758b;font-size:.8rem;font-weight:600}.kpi-value{color:#17263d;font-family:'Manrope';font-size:1.8rem;font-weight:800;margin-top:6px}
.kpi-help{color:#7b899b;font-size:.74rem;margin-top:2px}div.stButton>button{border-radius:9px;font-weight:650}
[data-testid="stDataFrame"]{border:1px solid #e5ebf2;border-radius:10px}
</style>""",unsafe_allow_html=True)

def connect():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; return con
def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS enquiries(id INTEGER PRIMARY KEY,student_ref TEXT,created_at TEXT,course TEXT,branch TEXT,source TEXT,counsellor TEXT,stage TEXT,first_response_mins INTEGER,touchpoints INTEGER,next_followup TEXT,enrolled INTEGER,lost_reason TEXT)""")
        con.execute("""CREATE TABLE IF NOT EXISTS support_queries(id INTEGER PRIMARY KEY,student_ref TEXT,category TEXT,priority TEXT,created_at TEXT,resolved_at TEXT,status TEXT,assigned_team TEXT)""")
        con.execute("CREATE TABLE IF NOT EXISTS activity_events(id INTEGER PRIMARY KEY AUTOINCREMENT,event_time TEXT NOT NULL,entity_type TEXT NOT NULL,entity_ref TEXT NOT NULL,action TEXT NOT NULL,details TEXT NOT NULL,actor TEXT NOT NULL DEFAULT \"Demo Operator\")")
        if con.execute("SELECT COUNT(*) FROM enquiries").fetchone()[0]==0:
            from src.demo_data import make_demo_data
            leads,queries=make_demo_data()
            leads.to_sql("enquiries",con,index=False,if_exists="append")
            queries.to_sql("support_queries",con,index=False,if_exists="append")
def read_table(name):
    with connect() as con: return pd.read_sql_query("SELECT * FROM "+name,con)
def log_event(entity_type,entity_ref,action,details):
    with connect() as con:
        con.execute("INSERT INTO activity_events(event_time,entity_type,entity_ref,action,details) VALUES(?,?,?,?,?)",(pd.Timestamp.now().isoformat(timespec="seconds"),entity_type,str(entity_ref),action,details))

def metric(label,value,help_text):
    st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-help">{help_text}</div></div>',unsafe_allow_html=True)

init_db()
leads=read_table("enquiries"); queries=read_table("support_queries")
leads["created_at"]=pd.to_datetime(leads.created_at,errors="coerce")
leads["next_followup"]=pd.to_datetime(leads.next_followup,errors="coerce")
queries["created_at"]=pd.to_datetime(queries.created_at,errors="coerce")
queries["resolved_at"]=pd.to_datetime(queries.resolved_at,errors="coerce")
ranked=prioritise_enquiries(leads)
with st.sidebar:
    st.markdown("## ◈ AdmissionFlow"); st.caption("EDUCATION OPERATIONS INTELLIGENCE")
    page=st.radio("WORKSPACE",["Executive Overview","Workflow Desk","Admissions Funnel","Action Prioritisation","Counsellor Performance","Student Support SLA","Cohort & Channel Analysis","Data Quality & Export","Audit Trail","Pilot Measurement"])
    st.divider(); st.caption("DEMO MODE"); st.warning("All records are synthetic. No real student data."); st.caption("Independent portfolio project • v2.0")
st.markdown('<div class="hero"><h1>AdmissionFlow</h1><p>From enquiry records to operational decisions — admissions, follow-ups and student support in one intelligence workspace.</p></div>',unsafe_allow_html=True)
st.caption("Decision-support prototype · Synthetic demonstration dataset · Not affiliated with any institution")

if page=="Executive Overview":
    k=calculate_kpis(leads,queries); cols=st.columns(5)
    for c,item in zip(cols,[("Enquiries",f"{k['enquiries']:,}","Synthetic lead records"),("Recorded enrolments",f"{k['enrolled']:,}","Outcome captured in demo data"),("Observed conversion",f"{k['conversion_rate']:.1%}","Descriptive; not a forecast"),("Follow-ups overdue",f"{k['overdue_followups']:,}","Open leads past due date"),("Open support cases",f"{k['open_queries']:,}","Unresolved student queries")]):
        with c: metric(*item)
    a,b=st.columns([1.2,1])
    with a:
        st.subheader("Admissions stage distribution"); funnel=build_funnel(leads)
        st.plotly_chart(px.funnel(funnel,x="count",y="stage",color_discrete_sequence=["#087f8c"]),use_container_width=True)
    with b:
        st.subheader("Operational attention"); st.metric("Median first response",f"{k['median_response_hours']:.1f} hrs")
        st.metric("Support cases beyond 48h",k["queries_over_48h"]); st.metric("High-priority leads",int((ranked.priority_band=="High").sum()))
        st.info("Prioritisation is transparent rule-based triage, not an ML prediction.")
    st.subheader("What needs attention now")
    st.dataframe(ranked[ranked.priority_band.isin(["High","Medium"])][["student_ref","course","branch","stage","counsellor","next_followup","priority_score","priority_band","priority_reason"]].head(15),use_container_width=True,hide_index=True)
elif page=="Workflow Desk":
    st.subheader("Admissions operations workspace")
    st.caption("Create and update demo enquiries. Changes are recorded in the activity trail.")
    tab1,tab2,tab3=st.tabs(["Register enquiry","Update enquiry","Support case desk"])
    with tab1:
        with st.form("register_enquiry"):
            ref=st.text_input("Pseudonymous student reference")
            course=st.selectbox("Course",["JEE Classroom","NEET Classroom","JEE Online","NEET Online","Foundation"])
            branch=st.selectbox("Branch",["Kota","Delhi","Patna","Jaipur","Lucknow"])
            source=st.selectbox("Source",["Website","Walk-in","Referral","Social Media","Call","School Event"])
            counsellor=st.selectbox("Counsellor",["Counsellor A","Counsellor B","Counsellor C","Counsellor D","Counsellor E"])
            followup=st.date_input("Next follow-up",value=pd.Timestamp.now().date()+pd.Timedelta(days=1))
            submit=st.form_submit_button("Create enquiry",type="primary")
            if submit:
                ref=ref.strip().upper()
                if not ref or ref in set(leads.student_ref.astype(str)): st.error("Enter a unique pseudonymous reference.")
                else:
                    with connect() as con:
                        con.execute("INSERT INTO enquiries(student_ref,created_at,course,branch,source,counsellor,stage,first_response_mins,touchpoints,next_followup,enrolled,lost_reason) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",(ref,pd.Timestamp.now().date().isoformat(),course,branch,source,counsellor,"New",None,0,followup.isoformat(),0,None))
                    log_event("Enquiry",ref,"Created",f"Course={course}; branch={branch}; source={source}")
                    st.success("Enquiry created. Reload the page to refresh metrics.")
    with tab2:
        open_leads=leads[~leads.stage.isin(["Enrolled","Lost"])]
        if not open_leads.empty:
            ref=st.selectbox("Select enquiry to update",open_leads.student_ref.tolist())
            row=open_leads[open_leads.student_ref==ref].iloc[0]
            with st.form("update_enquiry"):
                stage=st.selectbox("Stage",["New","Contacted","Counselling","Enrolled","Lost"],index=["New","Contacted","Counselling","Enrolled","Lost"].index(row.stage))
                due=st.date_input("Next follow-up",value=pd.to_datetime(row.next_followup).date() if pd.notna(row.next_followup) else pd.Timestamp.now().date())
                touches=st.number_input("Contact attempts",min_value=0,value=int(row.touchpoints))
                save=st.form_submit_button("Save update",type="primary")
                if save:
                    with connect() as con:
                        con.execute("UPDATE enquiries SET stage=?,next_followup=?,touchpoints=?,enrolled=? WHERE student_ref=?",(stage,due.isoformat(),int(touches),1 if stage=="Enrolled" else 0,ref))
                    log_event("Enquiry",ref,"Updated",f"Stage={stage}; contact attempts={touches}")
                    st.success("Enquiry updated and event recorded.")
    with tab3:
        st.markdown("#### Create support case")
        with st.form("create_support_case",clear_on_submit=True):
            student=st.text_input("Pseudonymous student reference",key="support_student")
            category=st.selectbox("Issue category",["Academic","Fee / Payment","Batch / Schedule","Study Material","Technical"],key="support_category")
            priority=st.selectbox("Priority",["Low","Medium","High","Urgent"],key="support_priority")
            team=st.selectbox("Assigned team",["Academic Desk","Admissions","Student Support","Accounts"],key="support_team")
            create=st.form_submit_button("Create support case",type="primary")
            if create:
                student=student.strip().upper()
                if not student: st.error("A pseudonymous student reference is required.")
                else:
                    with connect() as con:
                        cur=con.execute("INSERT INTO support_queries(student_ref,category,priority,created_at,resolved_at,status,assigned_team) VALUES(?,?,?,?,?,?,?)",(student,category,priority,pd.Timestamp.now().isoformat(timespec="seconds"),None,"Open",team))
                        case_id=cur.lastrowid
                    log_event("Support case",case_id,"Created",f"Student={student}; category={category}; priority={priority}; team={team}")
                    st.success(f"Support case #{case_id} created.")
        st.markdown("#### Update existing case")
        open_cases=queries[queries.status!="Resolved"]
        if open_cases.empty: st.info("No open support cases.")
        else:
            case_ids=open_cases.id.astype(int).tolist()
            case_id=st.selectbox("Select open case",case_ids,format_func=lambda x:f"#{x} · {open_cases.loc[open_cases.id==x,'category'].iloc[0]} · {open_cases.loc[open_cases.id==x,'student_ref'].iloc[0]}")
            case=open_cases[open_cases.id==case_id].iloc[0]
            with st.form("update_support_case"):
                new_status=st.selectbox("Status",["Open","In Progress","Resolved"],index=["Open","In Progress","Resolved"].index(case.status))
                teams=["Academic Desk","Admissions","Student Support","Accounts"]
                new_team=st.selectbox("Assigned team",teams,index=teams.index(case.assigned_team))
                update_case=st.form_submit_button("Save case update",type="primary")
                if update_case:
                    resolved_at=pd.Timestamp.now().isoformat(timespec="seconds") if new_status=="Resolved" else None
                    with connect() as con:
                        con.execute("UPDATE support_queries SET status=?,assigned_team=?,resolved_at=? WHERE id=?",(new_status,new_team,resolved_at,int(case_id)))
                    log_event("Support case",case_id,"Updated",f"Status={new_status}; team={new_team}")
                    st.success("Support case updated and recorded in the activity trail.")
elif page=="Admissions Funnel":
    st.subheader("Admissions funnel diagnostics"); st.caption("Stage counts and rates from the synthetic event snapshot.")
    funnel=build_funnel(leads); a,b=st.columns(2)
    with a: st.plotly_chart(px.funnel(funnel,x="count",y="stage",title="Lead stage volume"),use_container_width=True)
    with b: st.plotly_chart(px.bar(funnel,x="stage",y="share_of_enquiries",title="Share of all enquiries",text_auto=".1%"),use_container_width=True)
    st.dataframe(funnel,use_container_width=True,hide_index=True)
    lost=leads[leads.stage=="Lost"]
    if len(lost): st.plotly_chart(px.bar(lost.groupby("lost_reason").size().reset_index(name="leads"),x="lost_reason",y="leads",title="Recorded loss reasons"),use_container_width=True)
elif page=="Action Prioritisation":
    st.subheader("Next-best-action queue"); st.write("A transparent score helps teams review which open enquiries may need attention first.")
    a,b=st.columns(2)
    with a: band=st.multiselect("Priority band",["High","Medium","Low"],default=["High","Medium"])
    with b: branches=st.multiselect("Branch",sorted(ranked.branch.dropna().unique()),default=[])
    view=ranked[ranked.priority_band.isin(band)].copy()
    if branches: view=view[view.branch.isin(branches)]
    st.dataframe(view[["student_ref","created_at","course","branch","source","counsellor","stage","next_followup","priority_score","priority_band","priority_reason","recommended_action"]],use_container_width=True,hide_index=True)
    st.download_button("Export prioritised queue",view.to_csv(index=False).encode(),"admissionflow_action_queue.csv","text/csv")
    with st.expander("Scoring methodology"):
        st.markdown("Overdue follow-up, due-today status, missing/slow first response, new stage and no recorded contact attempt contribute to the score. Score bands are operational review cues, not enrolment probabilities or a trained ML prediction.")
elif page=="Counsellor Performance":
    st.subheader("Counsellor workload & outcomes"); st.caption("Inspect workload balance and process indicators; do not rank individuals without context.")
    score=counsellor_scorecard(leads); st.dataframe(score,use_container_width=True,hide_index=True)
    if len(score): st.plotly_chart(px.scatter(score,x="assigned_enquiries",y="median_response_hours",size="enrolments",color="counsellor",hover_name="counsellor",title="Workload vs response time"),use_container_width=True)
    st.warning("Synthetic data cannot establish real employee performance. Consider shift, branch, lead mix and leave.")
elif page=="Student Support SLA":
    st.subheader("Student / parent support operations"); sla=query_sla_metrics(queries); cols=st.columns(4)
    for c,item in zip(cols,[("Total cases",sla["total"]),("Open cases",sla["open"]),("Beyond 48h",sla["over_48h"]),("Median resolution",f'{sla["median_resolution_hours"]:.1f} hrs')]):
        with c: metric(item[0],item[1],"Synthetic query records")
    q=queries.copy(); q["age_hours"]=((pd.Timestamp.now()-q.created_at).dt.total_seconds()/3600).round(1)
    st.plotly_chart(px.histogram(q,x="category",color="status",barmode="group",title="Query volume by category"),use_container_width=True)
    st.dataframe(q.sort_values("age_hours",ascending=False)[["student_ref","category","priority","status","assigned_team","age_hours"]],use_container_width=True,hide_index=True)
    st.caption("SLA thresholds are illustrative. An institution must define its own service standards.")
elif page=="Cohort & Channel Analysis":
    st.subheader("Cohort and acquisition channel analysis"); a,b=st.columns(2)
    with a: st.markdown("#### Monthly enquiry cohorts"); st.dataframe(build_cohort_table(leads),use_container_width=True,hide_index=True)
    with b: st.markdown("#### Source performance"); channel=channel_performance(leads); st.dataframe(channel,use_container_width=True,hide_index=True)
    st.plotly_chart(px.bar(channel,x="source",y="observed_conversion_rate",color="source",title="Observed conversion by source",text_auto=".1%"),use_container_width=True)
    st.caption("Descriptive differences are not causal; lead mix and cohort maturity matter.")
elif page=="Data Quality & Export":
    st.subheader("Data quality control"); quality=build_quality_report(leads,queries)
    st.dataframe(quality,use_container_width=True,hide_index=True); st.metric("Quality checks passed",f"{int((quality.status=='PASS').sum())}/{len(quality)}")
    st.markdown("#### Data dictionary")
    st.dataframe(pd.DataFrame([("student_ref","Pseudonymous synthetic identifier","String"),("created_at","Date enquiry entered system","Datetime"),("first_response_mins","Minutes to first response","Integer"),("touchpoints","Recorded contact attempts","Integer"),("stage","Current admissions stage","Category"),("next_followup","Next planned follow-up","Datetime"),("enrolled","Synthetic enrolled outcome","Boolean")],columns=["Field","Definition","Type"]),use_container_width=True,hide_index=True)
    for label,df,filename in [("enquiries",leads,"admissionflow_enquiries.csv"),("support queries",queries,"admissionflow_queries.csv"),("quality report",quality,"admissionflow_quality_report.csv")]:
        st.download_button("Download "+label,df.to_csv(index=False).encode(),filename,"text/csv")
elif page=="Audit Trail":
    st.subheader("Operational activity trail")
    events=read_table("activity_events")
    if events.empty: st.info("No actions recorded yet.")
    else:
        st.dataframe(events.sort_values("event_time",ascending=False),use_container_width=True,hide_index=True)
        st.download_button("Export activity log",events.to_csv(index=False).encode(),"activity_log.csv","text/csv")
else:
    st.subheader("Pilot measurement framework")
    st.write("A credible industry project needs a baseline, an agreed intervention and a measured comparison. This page defines a measurement plan; it does not claim a pilot has happened.")
    plan=pd.DataFrame([("Follow-up completion","Due follow-ups completed on time / all due follow-ups","Weekly"),("First-response time","Median minutes from enquiry to first response","Weekly"),("Enquiry conversion","Enrolled enquiries / eligible enquiries in mature cohort","Monthly"),("Query resolution time","Median hours from query creation to resolution","Weekly"),("Data completeness","Records passing required-field checks / all records","Weekly")],columns=["Metric","Definition","Cadence"])
    st.dataframe(plan,use_container_width=True,hide_index=True)
    for i,item in enumerate(["Interview authorised staff and participants with consent","Map the actual current-state process","Agree metric definitions and cohort eligibility","Capture baseline before intervention","Run a limited approved pilot with authorised or synthetic data","Compare outcomes and document confounders and limitations"]):
        st.checkbox(item,key=f"pilot_{i}")
    st.warning("No institution-specific problem or business impact is assumed. Validate with evidence before proposing a pilot.")
st.divider()
st.caption("AdmissionFlow v2.0 · Python · Streamlit · SQLite · Pandas · Plotly · Independent prototype · Synthetic data only")
