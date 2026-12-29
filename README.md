# AdmissionFlow — Education Operations Decision Intelligence

A domain-focused analytics and workflow prototype for admissions operations and student support. It combines an enquiry funnel, transparent follow-up triage, counsellor workload diagnostics, support-case SLA analysis, cohort/channel analysis and data-quality controls.

> Independent portfolio project. Not affiliated with, endorsed by, or built for ALLEN or any coaching institution. All bundled records are synthetic and do not describe any real institution.

## Product modules
- Executive Overview: operational KPIs, stage distribution and attention queue.
- Workflow Desk: create enquiries, update stages, set follow-up dates and record contact attempts.
- Audit Trail: inspect and export actions performed in the demo workspace.
- Admissions Funnel: stage counts, shares and loss-reason diagnostics.
- Action Prioritisation: explainable rule-based score and next-action queue.
- Counsellor Performance: workload, response-time and outcome diagnostics with fairness caveats.
- Student Support SLA: query ageing, resolution duration and category distribution.
- Cohort & Channel Analysis: monthly cohorts and descriptive acquisition-source outcomes.
- Data Quality & Export: validation checks, data dictionary and CSV exports.
- Pilot Measurement: baseline metrics and stakeholder validation checklist.

## Technical design
Python + Streamlit, SQLite, Pandas, Plotly; modular analytics and scoring logic; pytest unit tests.

## Run locally
    python -m venv .venv
    # Windows: .venv\Scripts\activate
    # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    streamlit run app.py

Run tests with: pytest -q

The demo database is generated deterministically from a fixed random seed at first launch. The app does not collect or transmit user data.

## Decision logic and responsible use
The action score is a transparent heuristic based on overdue follow-ups, response delay, missing response and contact history. It is not a machine-learning model, conversion probability or student-worth score. Counsellor metrics are descriptive and must not be used for individual performance decisions without context such as shift, lead mix, branch and leave.

## Metric definitions
- Observed conversion = synthetic records marked enrolled / all synthetic enquiry records.
- Follow-up overdue = open-stage records whose next-follow-up date is before today.
- First-response time = recorded minutes from enquiry creation to first response.
- Query ageing = elapsed time since creation for unresolved cases.
- Query resolution duration = elapsed time from creation to resolution for resolved cases.

These are illustrative definitions. An actual organisation must approve operational definitions, cohort maturity rules and SLA thresholds.

## Production gap
This is a portfolio prototype, not production-ready software. Before any real pilot it needs authentication, role-based access control, secure managed database, encryption, audit controls, backups, retention policies, privacy/legal review, monitoring, accessibility review and approved integrations. Do not enter real student/parent information.

## Business case study

See [`docs/EDUCATION_OPERATIONS_CASE_STUDY.md`](docs/EDUCATION_OPERATIONS_CASE_STUDY.md) for the problem hypotheses, evidence requirements, analytical approach, metric definitions, discovery protocol and interview-ready project summary. It is explicitly an independent case study; no internal ALLEN data or institution-specific performance claims are made.

## Evidence-led pilot plan
1. Interview authorised staff and participants with consent.
2. Map current-state workflows and identify a validated bottleneck.
3. Agree baseline definitions and a small pilot scope.
4. Run with synthetic or institution-approved data.
5. Compare before/after measures and document confounders.
6. Publish findings, limitations and next steps honestly.

No institution-specific problem or business impact is assumed without evidence.
