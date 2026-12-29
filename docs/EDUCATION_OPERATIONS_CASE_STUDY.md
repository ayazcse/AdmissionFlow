# Education Operations Analytics — Independent Case Study

## Executive question

How could an education provider use enquiry and student-support operations data to identify process friction and decide where to investigate first?

This is an **independent portfolio case study**, not an analysis of ALLEN's internal operations. No access to ALLEN internal systems, student records, employee records or confidential performance data was used. The included dataset is synthetic and cannot establish how any real institution performs.

## Problem framing

Education providers may operate across multiple courses, branches, acquisition channels and service teams. In such environments, leaders may need a consistent way to inspect:

- How enquiries move through defined stages.
- Whether follow-ups are completed on time.
- How long first responses take.
- Whether support cases remain unresolved beyond an agreed service window.
- Whether apparent branch, channel or counsellor differences are explained by workload and cohort mix.

These are **questions to validate**, not claims that a particular organisation has these problems.

## Hypotheses to test with authorised stakeholders

| Hypothesis | Evidence required | Analysis | Decision it could inform |
|---|---|---|---|
| Some enquiries wait too long for first response | Timestamped enquiry and first meaningful response | Median, p75 and p90 response time by cohort, branch and channel | Staffing windows and routing rules |
| Follow-ups are missed or delayed | Due date, completion event and outcome | On-time completion rate and overdue age buckets | Reminder and ownership workflow |
| Funnel drop-off differs by cohort or channel | Stage history and cohort maturity | Mature-cohort conversion, stage transition rates | Where to investigate counselling or acquisition journey |
| Support cases age without clear ownership | Case status history, assignment and resolution timestamps | Open-case ageing and resolution percentiles | Escalation and queue ownership |
| Workload differences distort staff comparisons | Assignment volume, shift, lead mix, leave and outcomes | Context-adjusted descriptive analysis | Fair workload review, not simplistic staff ranking |

## What the prototype demonstrates

1. **Funnel diagnostics:** stage volume and observed conversion, with explicit caveats about cohort maturity.
2. **Action prioritisation:** deterministic, explainable rules based on follow-up due dates, response latency and contact history. It is not an ML model or probability of enrolment.
3. **Channel and cohort analysis:** descriptive comparisons, not causal attribution.
4. **Support operations:** case ageing, resolution duration and category distribution.
5. **Data quality:** checks for key uniqueness, required identifiers, valid stages and outcome consistency.
6. **Workflow audit trail:** records actions performed in the demo workspace.
7. **Pilot measurement plan:** metric definitions and a protocol for baseline-versus-pilot evaluation.

## Synthetic-data findings: how to interpret them

The demo data generator creates 420 synthetic enquiries and 125 synthetic support cases using a fixed random seed. The figures shown in the live application are generated examples, not observations from an actual institute. They are useful for exercising the workflow and testing analytical code, but **must not be presented as industry benchmarks or evidence of business impact**.

## Recommended discovery process

1. Obtain permission from an organisation and identify a process owner.
2. Interview staff who voluntarily agree to participate; ask them to describe the workflow, exceptions and current measures.
3. Map the current process from enquiry capture through follow-up and support resolution.
4. Agree metric definitions, working-hour rules, cohort eligibility and privacy boundaries before collecting any data.
5. Establish a baseline using only approved, minimised data.
6. Co-design a small intervention with the process owner.
7. Run a time-boxed pilot with an owner, rollback plan and agreed success criteria.
8. Compare like-for-like periods and cohorts; record volume, staffing, seasonality and policy changes as confounders.
9. Publish sample sizes, missingness, limitations and results—including results that do not improve.

## Measurement specification

- **First-response time:** first meaningful response timestamp minus enquiry-created timestamp.
- **Follow-up completion rate:** due follow-ups completed within the agreed window divided by all follow-ups due in that window.
- **Mature-cohort enrolment conversion:** enrolled enquiries in a defined, sufficiently mature cohort divided by eligible enquiries in that cohort.
- **Support resolution time:** confirmed resolution timestamp minus case-created timestamp.
- **Open-case ageing:** current time minus case-created timestamp for unresolved cases.
- **Data completeness:** records with all agreed required fields divided by records sampled.

Use median and percentile measures alongside averages because operational waiting times are often skewed. Define exclusions and business hours before comparing periods.

## What would count as credible impact?

A result is credible only when it has:
- An approved baseline and comparison window.
- A documented sample and inclusion criteria.
- Traceable timestamps and consistent metric definitions.
- A comparison that accounts for staffing, volume, seasonality and cohort mix.
- A clear distinction between correlation and causation.
- Permission to publish the findings.

Do not claim that the prototype increased enrolments, reduced response times or improved student satisfaction until a real, authorised pilot demonstrates it.

## Current limitations and next engineering steps

This is a Streamlit + SQLite portfolio prototype. It is not production-ready and must not be used with real student or parent data. Before a real pilot it would require managed persistent storage, authentication, role-based access control, secure audit retention, encryption, backups, monitoring, retention/deletion controls, accessibility review and organisational privacy/security approval.

A production architecture should separate identity, operational records, analytics transformations and event history. The current local SQLite implementation is intentionally simpler for a low-cost demonstration.

## Interview-ready summary

"I built an independent education-operations decision-support prototype. I started with a set of operational questions, modelled a synthetic enquiry and support-case dataset, built transparent funnel and prioritisation logic, added workflow tracking and audit events, and documented how I would validate the problem and measure a pilot. I have deliberately not claimed that the data represents any real institute or that business impact has already been proven."
