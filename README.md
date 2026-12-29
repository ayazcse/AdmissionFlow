# AdmissionFlow

**Education Operations Intelligence System** — a practical prototype for managing student enquiries, follow-ups, counselling activity and query resolution.

> Independent portfolio project. Not affiliated with, endorsed by, or built for ALLEN or any other institution. Demo records are synthetic and do not represent a real institution or its performance.

## Modules
- **Overview:** operational snapshot and funnel indicators.
- **Enquiry CRM:** capture, search and update prospective student enquiries.
- **Follow-up Desk:** track next actions and overdue follow-ups.
- **Counselling:** record counselling outcomes and next steps.
- **Query Resolution:** log student/parent questions and resolution status.
- **Insights & Export:** review trends and download CSV data.
- **Audit Trail:** see recent changes made in the current local database.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app creates a local SQLite database at `data/admissionflow.db` and seeds it with clearly labelled synthetic demo records on first launch. Keep this database private; do not commit real student or parent data.

## Deployment

The included `render.yaml` is a starter deployment blueprint. For a real pilot, configure persistent storage for the SQLite database or migrate to a managed database before relying on data across restarts. A free/ephemeral filesystem is not suitable for durable records.

## Important limitations

This is a single-user prototype, not a production student information system. It does not yet provide authentication, role-based permissions, encryption/key management, institution integrations, automated email/SMS/WhatsApp, backups, or a security/compliance review. Do not enter real personal, academic, payment, or other sensitive information.

## Validate before proposing a pilot

1. Speak with students/parents and staff only with their consent.
2. Map the current enquiry-to-enrolment and query-resolution workflows.
3. Identify a measurable baseline (response time, missed follow-ups, unresolved queries).
4. Run a small, approved test using synthetic or properly authorised data.
5. Compare outcomes and document limitations honestly.

No institution-specific workflow problem is assumed to exist until validated with its people and evidence.
