# Support SLA and CSAT

> Synthetic case study. The data is fictional and was generated for this project. Analysis in Python (pandas); a Power BI draft is also included but not tested (see "Power BI status").

## Business question
Which ticket categories miss their resolution SLA most often, and are late tickets linked to lower customer satisfaction?

## Key findings
- **SLA:** 226 of 279 resolved tickets met SLA (**81.0%**). 18 tickets are still open.
- **Billing is the problem category:** 52.6% met SLA (30 of 57), far below Bug Report (80.0%), Login/Access (89.6%), Feature Request (91.7%) and How-To (93.2%). Billing also has the lowest average CSAT (2.95).
- **Late tickets are rated much lower:** average CSAT 4.28 for tickets that met SLA, 1.97 for tickets that breached it.
- **Priority does not explain it.** SLA met is 78% to 83% across P1 to P4.
- **Agents range from 68% to 90%** SLA met (Hassan 68.0%, Rana 70.0% at the low end; Karim 90.0%, Laila 89.5% at the high end). By tier: L1 83.1%, L2 78.8%, L3 77.8%.
- **No monthly trend** (77% to 88% between January and June).

![sla and csat](images/sla_and_csat.svg)
![sla by month](images/sla_by_month.svg)

## Method
Cleaning rules (same as `Queries.pq`):
- Dropped 3 exact duplicate rows: 300 raw rows become 297 tickets.
- CSAT 0 is a placeholder and is treated as missing: 207 valid scores. Average CSAT is 3.85 (3.63 if the zeros were kept).
- SLA status applies to resolved tickets only (resolution hours <= SLA hours). Open tickets are left out of the SLA %.
- Data Export has 4 tickets, all open, so its SLA % is blank.

## Validation
`analysis.py` asserts 297 unique tickets, 279 resolved, 226 met SLA, 18 open, 207 valid CSAT scores and average CSAT of 3.85. The checks pass. `Expected_Results.json` holds the same reference figures.

## What I would check next
1. Billing: is the SLA target realistic, or is the process the issue?
2. Look at the breached Billing tickets by agent and priority.
3. Check whether low-SLA agents handle harder tickets.

## Limits
Small synthetic sample. The CSAT gap is an association, not a cause: unhappy customers may also be the ones with harder tickets. Per-agent results rest on 17 to 35 resolved tickets each, so they are unstable.

## Files
`Synthetic_Inputs.xlsx`, `analysis.py`, `Expected_Results.json`, `Queries.pq`, `Measures.dax`, `.pbix` draft.

## Run it
```
pip install -r requirements.txt
python analysis.py
```
Reads `Synthetic_Inputs.xlsx`, runs the checks, prints the tables, and writes the CSV summaries and the charts in `images/`.

## Power BI status
A generated `.pbix` draft is included. It has not been opened or tested in Power BI Desktop, and the M and DAX in `Queries.pq` and `Measures.dax` have not been run there. Relationships, refresh, visuals and slicers still need native testing. Every number in this README comes from `analysis.py` (pandas), not from Power BI.

---
Synthetic data, prepared with assistant support. Not prior independent work and not a real company engagement. No employer or customer data is included.
