from __future__ import annotations

import sqlite3
from pathlib import Path
from datetime import date, datetime, timedelta

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"
DB_PATH = DATA_DIR / "admissionflow.db"
DATA_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="AdmissionFlow | Operations Intelligence", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:#f4f7fb;color:#14233b;}
[data-testid="stSidebar"] {background:#101e35;}
[data-testid="stSidebar"] * {color:#e9f0fb !important;}
.block-container {padding-top:2rem;padding-bottom:3rem;max-width:1440px;}
h1,h2,h3 {font-family:'Manrope',sans-serif;color:#14233b;letter-spacing:-.035em;}
.hero {background:linear-gradient(115deg,#142743,#1e4664);padding:26px 30px;border-radius:18px;color:white;margin-bottom:22px;box-shadow:0 12px 28px #10233b18;}
.hero h1 {color:white;font-size:2rem;margin:0 0 5px 0;}
.hero p {color:#d4e2f0;margin:0;font-size:.96rem;}
.kpi {background:white;border:1px solid #e5ebf2;border-radius:15px;padding:18px 20px;min-height:116px;box-shadow:0 4px 14px #10233b08;}
.kpi-label {color:#64748b;font-size:.82rem;font-weight:600;}
.kpi-value {color:#13243d;font-family:'Manrope';font-size:1.8rem;font-weight:800;margin-top:7px;}
.kpi-note {color:#718096;font-size:.76rem;margin-top:2px;}
.section-note {color:#68788e;font-size:.9rem;margin-top:-8px;margin-bottom:18px;}
div.stButton > button {border-radius:10px;font-weight:600;border:0;padding:.55rem 1rem;}
div.stButton > button[kind="primary"] {background:#087f8c;color:white;}
[data-testid="stDataFrame"] {border:1px solid #e5ebf2;border-radius:12px;}
</style>
""", unsafe_allow_html=True)


def db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS enquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT, student TEXT NOT NULL, phone TEXT,
            email TEXT, course TEXT, source TEXT, status TEXT DEFAULT 'New',
            owner TEXT, created_at TEXT, next_followup TEXT, notes TEXT
        );
        CREATE TABLE IF NOT EXISTS counselling (
            id INTEGER PRIMARY KEY AUTOINCREMENT, enquiry_id INTEGER, session_date TEXT,
            counsellor TEXT, outcome TEXT, next_step TEXT
        );
        CREATE TABLE IF NOT EXISTS queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT, student TEXT, category TEXT,
            priority TEXT, question TEXT, status TEXT DEFAULT 'Open',
            assigned_to TEXT, created_at TEXT, resolution TEXT
        );
        CREATE TABLE IF NOT EXISTS audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, record_type TEXT,
            record_id INTEGER, details TEXT, created_at TEXT
        );
        """)
        count = con.execute("SELECT COUNT(*) FROM enquiries").fetchone()[0]
        if count == 0:
            today = date.today()
            sample = [
                ("Aarav Sharma","9000000001","aarav.demo@example.com","JEE Classroom","Website","New","Team A",today.isoformat(),(today+timedelta(days=1)).isoformat(),"Synthetic demo enquiry"),
                ("Isha Verma","9000000002","isha.demo@example.com","NEET Classroom","Walk-in","Contacted","Team B",(today-timedelta(days=2)).isoformat(),today.isoformat(),"Synthetic demo enquiry"),
                ("Kabir Singh","9000000003","kabir.demo@example.com","JEE Online","Referral","Counselling","Team A",(today-timedelta(days=3)).isoformat(),(today+timedelta(days=2)).isoformat(),"Synthetic demo enquiry"),
                ("Meera Gupta","9000000004","meera.demo@example.com","Foundation","Social Media","Enrolled","Team C",(today-timedelta(days=5)).isoformat(),"","Synthetic demo enquiry"),
                ("Rohan Das","9000000005","rohan.demo@example.com","NEET Classroom","Website","Lost","Team B",(today-timedelta(days=8)).isoformat(),"","Synthetic demo enquiry"),
                ("Anaya Khan","9000000006","anaya.demo@example.com","JEE Classroom","Call","New","Team A",today.isoformat(),(today-timedelta(days=1)).isoformat(),"Synthetic demo enquiry"),
            ]
            con.executemany("INSERT INTO enquiries(student,phone,email,course,source,status,owner,created_at,next_followup,notes) VALUES(?,?,?,?,?,?,?,?,?,?)", sample)
            con.executemany("INSERT INTO queries(student,category,priority,question,status,assigned_to,created_at,resolution) VALUES(?,?,?,?,?,?,?,?)", [
                ("Aarav Sharma","Fee / Payment","High","Need clarification on instalment schedule","Open","Front Desk",today.isoformat(),""),
                ("Isha Verma","Batch / Schedule","Medium","Requesting updated batch timing","In Progress","Counselling",(today-timedelta(days=1)).isoformat(),""),
                ("Kabir Singh","Study Material","Low","Where can the practice sheets be accessed?","Resolved", "Academic Desk",(today-timedelta(days=2)).isoformat(),"Shared demo resource instructions"),
            ])
            con.execute("INSERT INTO audit(action,record_type,record_id,details,created_at) VALUES(?,?,?,?,?)", ("DEMO_SEED","system",0,"Synthetic sample records created",datetime.now().isoformat(timespec="seconds")))


def read_df(query, params=()):
    with db() as con:
        return pd.read_sql_query(query, con, params=params)


def audit(action, kind, rid, details):
    with db() as con:
        con.execute("INSERT INTO audit(action,record_type,record_id,details,created_at) VALUES(?,?,?,?,?)", (action,kind,rid,details,datetime.now().isoformat(timespec="seconds")))


def kpi(label, value, note):
    st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>', unsafe_allow_html=True)

init_db()
with st.sidebar:
    st.markdown("## 🎓 AdmissionFlow")
    st.caption("EDUCATION OPERATIONS INTELLIGENCE")
    page = st.radio("WORKSPACE", ["Overview","Enquiry CRM","Follow-up Desk","Counselling","Query Resolution","Insights & Export","Audit Trail"], label_visibility="collapsed")
    st.divider()
    st.caption("DEMO ENVIRONMENT")
    st.warning("Sample records are synthetic. Do not enter real student or parent data.")

st.markdown('<div class="hero"><h1>AdmissionFlow</h1><p>Bring enquiries, follow-ups and student support into one clear operational workspace.</p></div>', unsafe_allow_html=True)

all_enquiries = read_df("SELECT * FROM enquiries ORDER BY id DESC")
all_queries = read_df("SELECT * FROM queries ORDER BY id DESC")

if page == "Overview":
    st.subheader("Operations overview")
    st.markdown('<div class="section-note">A snapshot of the current demo workspace.</div>', unsafe_allow_html=True)
    total = len(all_enquiries)
    active = int((~all_enquiries.status.isin(["Enrolled","Lost"])).sum()) if total else 0
    enrolled = int((all_enquiries.status == "Enrolled").sum()) if total else 0
    overdue = int(((pd.to_datetime(all_enquiries.next_followup, errors="coerce").dt.date < date.today()) & (~all_enquiries.status.isin(["Enrolled","Lost"]))).sum()) if total else 0
    open_q = int((~all_queries.status.eq("Resolved")).sum()) if len(all_queries) else 0
    cols = st.columns(4)
    for col, args in zip(cols, [("Total enquiries",total,"All captured records"),("Active pipeline",active,"Not enrolled or closed"),("Enrolled",enrolled,"Recorded enrolments"),("Overdue follow-ups",overdue,"Require attention")]):
        with col: kpi(*args)
    st.write("")
    left,right = st.columns([1.25,1])
    with left:
        st.markdown("#### Enquiry pipeline")
        if total:
            funnel = all_enquiries.groupby("status").size().reset_index(name="Enquiries").sort_values("Enquiries",ascending=False)
            st.bar_chart(funnel.set_index("status"))
        else: st.info("No enquiries yet.")
    with right:
        st.markdown("#### Query desk")
        kpi("Unresolved queries",open_q,"Open and in-progress requests")
        st.write("")
        st.markdown("#### Attention required")
        if overdue:
            st.error(f"{overdue} follow-up(s) are overdue. Open the Follow-up Desk to review.")
        else: st.success("No overdue follow-ups in this workspace.")
    st.markdown("#### Recent enquiries")
    st.dataframe(all_enquiries[["id","student","course","source","status","owner","next_followup"]].head(6), use_container_width=True, hide_index=True)

elif page == "Enquiry CRM":
    st.subheader("Enquiry CRM")
    st.markdown('<div class="section-note">Capture and maintain prospective student enquiries.</div>', unsafe_allow_html=True)
    with st.expander("＋ Add new enquiry", expanded=False):
        with st.form("new_enquiry", clear_on_submit=True):
            c1,c2 = st.columns(2)
            student = c1.text_input("Student name *")
            phone = c2.text_input("Phone (demo only)")
            email = c1.text_input("Email (demo only)")
            course = c2.selectbox("Interested programme",["JEE Classroom","NEET Classroom","JEE Online","NEET Online","Foundation","Other"])
            source = c1.selectbox("Lead source",["Website","Walk-in","Referral","Social Media","Call","Other"])
            owner = c2.text_input("Assigned team / owner")
            follow = c1.date_input("Next follow-up", value=date.today()+timedelta(days=1))
            notes = st.text_area("Notes")
            submitted = st.form_submit_button("Save enquiry", type="primary")
            if submitted:
                if not student.strip(): st.error("Student name is required.")
                else:
                    with db() as con:
                        cur = con.execute("INSERT INTO enquiries(student,phone,email,course,source,status,owner,created_at,next_followup,notes) VALUES(?,?,?,?,?,?,?,?,?,?)",(student.strip(),phone,email,course,source,"New",owner,date.today().isoformat(),follow.isoformat(),notes))
                        rid = cur.lastrowid
                    audit("CREATE","enquiry",rid,f"Created enquiry for {student.strip()}")
                    st.success("Enquiry saved."); st.rerun()
    search = st.text_input("Search by student, course, phone or email")
    view = all_enquiries.copy()
    if search:
        mask = view.astype(str).apply(lambda col: col.str.contains(search,case=False,na=False)).any(axis=1)
        view = view[mask]
    st.dataframe(view[["id","student","phone","email","course","source","status","owner","created_at","next_followup"]], use_container_width=True, hide_index=True)
    st.markdown("#### Update enquiry")
    if len(all_enquiries):
        ids = all_enquiries.id.astype(int).tolist()
        selected = st.selectbox("Enquiry ID",ids,format_func=lambda x: f"#{x} · {all_enquiries.loc[all_enquiries.id==x,'student'].iloc[0]}")
        row = all_enquiries[all_enquiries.id==selected].iloc[0]
        with st.form("update_enquiry"):
            new_status = st.selectbox("Status",["New","Contacted","Counselling","Enrolled","Lost"],index=["New","Contacted","Counselling","Enrolled","Lost"].index(row.status))
            new_owner = st.text_input("Owner",value=row.owner or "")
            new_follow = st.date_input("Next follow-up",value=pd.to_datetime(row.next_followup).date() if row.next_followup else date.today())
            if st.form_submit_button("Update record",type="primary"):
                with db() as con: con.execute("UPDATE enquiries SET status=?,owner=?,next_followup=? WHERE id=?",(new_status,new_owner,new_follow.isoformat(),int(selected)))
                audit("UPDATE","enquiry",int(selected),f"Status changed to {new_status}"); st.success("Record updated."); st.rerun()
    else: st.info("Add an enquiry to get started.")

elif page == "Follow-up Desk":
    st.subheader("Follow-up desk")
    st.markdown('<div class="section-note">Prioritise the next action and reduce missed follow-ups.</div>', unsafe_allow_html=True)
    f = all_enquiries[~all_enquiries.status.isin(["Enrolled","Lost"])].copy()
    f["followup_date"] = pd.to_datetime(f.next_followup,errors="coerce").dt.date
    f["attention"] = f.followup_date.apply(lambda x: "Not scheduled" if pd.isna(x) else ("Overdue" if x < date.today() else ("Due today" if x == date.today() else "Upcoming")))
    st.dataframe(f[["id","student","course","status","owner","followup_date","attention"]].sort_values("followup_date",na_position="first"),use_container_width=True,hide_index=True)
    st.caption("Update the next follow-up date from the Enquiry CRM page.")

elif page == "Counselling":
    st.subheader("Counselling log")
    st.markdown('<div class="section-note">Record counselling outcomes and agreed next steps.</div>', unsafe_allow_html=True)
    with st.form("counselling_form"):
        if len(all_enquiries):
            eid = st.selectbox("Related enquiry",all_enquiries.id.astype(int).tolist(),format_func=lambda x: f"#{x} · {all_enquiries.loc[all_enquiries.id==x,'student'].iloc[0]}")
        else: eid = None; st.info("Create an enquiry first.")
        c1,c2 = st.columns(2)
        session_date = c1.date_input("Session date",value=date.today())
        counsellor = c2.text_input("Counsellor / owner")
        outcome = st.selectbox("Outcome",["Interested","Needs parent discussion","Follow-up required","Not interested","Enrolled"])
        next_step = st.text_area("Agreed next step")
        submit = st.form_submit_button("Save counselling record",type="primary",disabled=eid is None)
        if submit:
            with db() as con:
                cur = con.execute("INSERT INTO counselling(enquiry_id,session_date,counsellor,outcome,next_step) VALUES(?,?,?,?,?)",(int(eid),session_date.isoformat(),counsellor,outcome,next_step))
                rid = cur.lastrowid
                if outcome == "Enrolled": con.execute("UPDATE enquiries SET status='Enrolled' WHERE id=?",(int(eid),))
                elif outcome in ["Interested","Needs parent discussion","Follow-up required"]: con.execute("UPDATE enquiries SET status='Counselling' WHERE id=?",(int(eid),))
            audit("CREATE","counselling",rid,f"Counselling outcome: {outcome}"); st.success("Counselling record saved."); st.rerun()
    logs = read_df("SELECT c.id,c.enquiry_id,e.student,c.session_date,c.counsellor,c.outcome,c.next_step FROM counselling c LEFT JOIN enquiries e ON e.id=c.enquiry_id ORDER BY c.id DESC")
    st.dataframe(logs,use_container_width=True,hide_index=True)

elif page == "Query Resolution":
    st.subheader("Student & parent query desk")
    st.markdown('<div class="section-note">Track questions, ownership, priority and resolution.</div>', unsafe_allow_html=True)
    with st.expander("＋ Log a query"):
        with st.form("new_query",clear_on_submit=True):
            student = st.text_input("Student / reference name")
            category = st.selectbox("Category",["Fee / Payment","Batch / Schedule","Study Material","Academic","Admission","Other"])
            priority = st.selectbox("Priority",["Low","Medium","High","Urgent"])
            question = st.text_area("Question / issue")
            assigned = st.text_input("Assigned team")
            if st.form_submit_button("Create query",type="primary"):
                if not question.strip(): st.error("Please describe the query.")
                else:
                    with db() as con:
                        cur = con.execute("INSERT INTO queries(student,category,priority,question,status,assigned_to,created_at,resolution) VALUES(?,?,?,?,?,?,?,?)",(student,category,priority,question,"Open",assigned,date.today().isoformat(),""))
                        rid = cur.lastrowid
                    audit("CREATE","query",rid,"New query logged"); st.success("Query created."); st.rerun()
    st.dataframe(all_queries[["id","student","category","priority","question","status","assigned_to","created_at"]],use_container_width=True,hide_index=True)
    if len(all_queries):
        qid = st.selectbox("Update query",all_queries.id.astype(int).tolist(),format_func=lambda x: f"#{x} · {all_queries.loc[all_queries.id==x,'category'].iloc[0]}")
        qrow = all_queries[all_queries.id==qid].iloc[0]
        with st.form("resolve_query"):
            qstatus = st.selectbox("Status",["Open","In Progress","Resolved"],index=["Open","In Progress","Resolved"].index(qrow.status))
            resolution = st.text_area("Resolution / response",value=qrow.resolution or "")
            if st.form_submit_button("Save query update",type="primary"):
                with db() as con: con.execute("UPDATE queries SET status=?,resolution=? WHERE id=?",(qstatus,resolution,int(qid)))
                audit("UPDATE","query",int(qid),f"Status changed to {qstatus}"); st.success("Query updated."); st.rerun()

elif page == "Insights & Export":
    st.subheader("Insights & export")
    st.markdown('<div class="section-note">Explore the demo data and export records for further analysis.</div>',unsafe_allow_html=True)
    c1,c2 = st.columns(2)
    with c1:
        st.markdown("#### Enquiries by source")
        if len(all_enquiries): st.bar_chart(all_enquiries.groupby("source").size())
    with c2:
        st.markdown("#### Enquiries by programme")
        if len(all_enquiries): st.bar_chart(all_enquiries.groupby("course").size())
    st.markdown("#### Conversion snapshot")
    if len(all_enquiries):
        enrolled = int((all_enquiries.status=="Enrolled").sum())
        st.metric("Enrolled share of recorded enquiries",f"{enrolled/len(all_enquiries):.1%}",help="Descriptive ratio for records in this local demo database only; not a forecast or benchmark.")
    st.download_button("Download enquiries CSV",all_enquiries.to_csv(index=False).encode("utf-8"),"admissionflow_enquiries.csv","text/csv")
    st.download_button("Download queries CSV",all_queries.to_csv(index=False).encode("utf-8"),"admissionflow_queries.csv","text/csv")
    st.caption("All charts and metrics reflect only the local workspace records. Seeded records are synthetic.")

elif page == "Audit Trail":
    st.subheader("Activity trail")
    st.markdown('<div class="section-note">Recent create and update events recorded by this prototype.</div>',unsafe_allow_html=True)
    logs = read_df("SELECT id,action,record_type,record_id,details,created_at FROM audit ORDER BY id DESC LIMIT 200")
    st.dataframe(logs,use_container_width=True,hide_index=True)

st.divider()
st.caption("AdmissionFlow · Independent prototype · Synthetic demo data · Not affiliated with any coaching institute")
