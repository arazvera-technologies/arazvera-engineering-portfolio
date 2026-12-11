# ARAZVERA | Bounded Python/API QA pilot scopes

**Public buyer-facing scope guide | revised 11 December 2026**

A small, test-backed engineering deliverable without committing to an open-ended software rebuild. Every engagement begins with a written brief and a review of the proposed inputs, outputs, dependencies and acceptance criteria. Public laboratory evidence is not customer production experience.

## Pilot A — Supplier and data preflight

**Typical scope**
- Review one agreed CSV/JSON/API input contract.
- Define required fields, types, identifiers and validation rules.
- Exercise missing values, duplicates, malformed values and agreed boundary cases.
- Produce deterministic findings, a reproducible test set and a concise handover.

**Acceptance evidence:** named positive and negative test cases, example reports, known limitations and buyer review.

## Pilot B — API reliability and regression

**Typical scope**
- Scope one or more documented endpoints or a small integration boundary.
- Test expected responses, invalid inputs, authentication failures and agreed error cases.
- Add regression coverage for idempotency, retries or replay protection where applicable.
- Deliver a minimal reproducible report and technical handover.

**Acceptance evidence:** agreed endpoint contract, reproducible tests, defect/finding log and written buyer acceptance.

## Optional pilot C — Static workflow export review

A source-free review of one sanitized workflow export may be considered where the export can be assessed without live credentials, production access or confidential customer data. Findings and exclusions are agreed before review. This is not a security certification or approval to deploy the workflow.

## Commercial and delivery process

1. Send a short written brief with the problem, stack, sanitized sample and desired outcome.
2. Confirm technical fit, exclusions, access requirements and acceptance criteria.
3. Receive a written, scope-specific proposal covering deliverables, milestones, schedule, commercial terms, rights and responsibilities.
4. Start only after the parties have approved the written agreement and verified that the proposed engagement is legally and operationally permissible.
5. Review the agreed evidence and handover before acceptance.

**No public hourly rate, fixed project price or preset package fee is offered.** Scope, price and schedule are agreed individually after requirements and delivery dependencies are reviewed. Customer-owned infrastructure, API accounts and third-party licences remain under the customer's control.

## Public evidence

- Portfolio and synthetic labs: https://github.com/arazvera-technologies/arazvera-engineering-portfolio
- Signed/retryable webhook lab: https://github.com/arazvera-technologies/arazvera-engineering-portfolio/tree/main/projects/06_resilient_webhook_pipeline
- CSV/SQLite reconciliation lab: https://github.com/arazvera-technologies/arazvera-engineering-portfolio/tree/main/projects/07_data_reconciliation_lab
- Interactive synthetic demonstration: https://arazvera-technologies.github.io/lab/
- English backend resume: https://github.com/arazvera-technologies/arazvera-engineering-portfolio/blob/main/resumes/level-2/ARAZVERA_Level2_Backend_Systems_Resume_EN.pdf

## Legal and engagement eligibility

Any cross-border engagement is considered only after the parties verify applicable contracting, export/sanctions, data-protection, source/IP, platform and payment-provider requirements. No payment method, jurisdictional eligibility or platform availability is guaranteed. If a lawful, workable arrangement cannot be confirmed, the engagement will not proceed. No workaround or circumvention is offered.

**Written intake:** contact.arazvera@gmail.com. Include the business issue, technology stack, sanitized example, desired acceptance criteria and preferred timeframe. Do not send credentials, API keys or confidential customer files.

Source licensing is a separate preliminary track. No private source product is unconditionally approved for sale or transfer.
