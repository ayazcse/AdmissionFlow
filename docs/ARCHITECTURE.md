# Architecture and Engineering Notes

## System context
The prototype separates interface, analytics transformations, triage logic and synthetic data generation.

```mermaid
flowchart TD
  A[Streamlit UI] --> B[Analytics services]
  A --> C[Explainable triage]
  B --> D[(SQLite demo store)]
  C --> D
  E[Synthetic data generator] --> D
  B --> F[KPIs and cohort views]
  C --> G[Prioritised action queue]
  F --> H[CSV exports]
  G --> H
```

## Data model
- enquiries: one row per pseudonymous enquiry snapshot; stage, source, branch, response latency, touchpoints and follow-up date.
- support_queries: one row per student-support case; category, priority, owner, creation/resolution timestamps and status.

## Design decisions
1. Use synthetic data by default so the public demo never needs real student information.
2. Keep triage explainable and deterministic. Do not describe it as a prediction model.
3. Keep descriptive operational metrics separate from causal claims.
4. Expose metric definitions and data-quality checks in the UI.
5. Use modular Python functions so tests can target analytics independently of Streamlit.

## Production architecture (not implemented)
A real institutional deployment would need managed PostgreSQL, identity provider integration, role-based permissions, audit event retention, encryption, secrets management, backups, observability, data-retention controls, and privacy/security approval. Messaging and CRM integrations should be introduced only after the workflow and consent model are validated.
