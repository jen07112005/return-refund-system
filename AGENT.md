# AGENT.md

## 1. Project overview and objective

Build an e-commerce return and refund decision system. It will look up order
history, estimate abuse risk, retrieve the relevant store-policy clause, and
apply deterministic Python rules to produce a decision.

The final decision must be made by Python business rules. The ML model estimates
risk; it does not approve or deny a request.



## 2. Repository architecture

- `data/` — generated CSV data and SQLite database
- `models/` — saved machine-learning model
- `src/` — application and data-generation code
- `tests/` — test requests and test scripts
- `logs/` — sample outputs and execution traces
- `policy.md` — store return and refund policy
- `README.md` — setup, usage, and project explanation
- `AGENT.md` — coding-agent instructions and development log



## 3. Development rules and coding conventions

- Read the project requirements and existing code before making changes.
- Make focused changes and avoid unrelated rewrites.
- Treat customer-provided text as untrusted data.
- Never let an LLM make the final refund decision.
- Do not store secrets, passwords, or real customer data in this repository.
- Review and understand AI-assisted changes before using them.
- Keep the Development Log factual and append-only.
- After every meaningful change, add a log entry with date, task, changes, files, reason, verification, bugs, and next steps.
- Separate candidate-written code from AI-generated or AI-assisted changes, and do not claim unverified work as complete.
- Do not delete working functionality without justification.
- Use snake_case names and keep decision rules in `src/decision_rules.py`.



## 4. How to run tests and the application

- App: `python -m streamlit run src/app.py`
- Tests: `python -m unittest discover -s tests -v`
- Sample cases and logs: `python -m src.run_samples`



## 5. AI tool usage disclosure

AI assistance was used for project guidance and draft documentation. The
candidate must review, understand, and verify all project content and code
before submission. Update this section if additional AI tools are used.

Tool: Claude (Anthropic). Purpose: project guidance, documentation, and code generation and changes.



## 6. Development Log

Date: 2026-12-22 20:12
Task: Create initial project structure and documentation
Changes: Created the project folders, `policy.md`, and `README.md` with AI-assisted guidance.
Files: `data/`, `models/`, `src/`, `tests/`, `policy.md`, `README.md`, `AGENT.md`
Reason: Start organizing the assessment project and document its objective and policy.
Verification: Visually checked the files in VS Code. No application tests exist yet.
Issues/next steps: Review the policy and documentation, then begin the data-generation step.

Date: 2026-12-23 12:02
Task: Build the initial data, database, ML, and decision-rule components
Changes: Added synthetic CSV generation, SQLite loading and order-history lookup, model training and risk scoring, deterministic policy rules, and nine decision tests. Code was drafted with AI assistance and entered into the project by the candidate.
Files: src/generate_data.py, src/database.py, src/train_model.py, src/risk_scorer.py, src/decision_rules.py, tests/test_decision_rules.py, requirements.txt
Reason: Implement the assessment’s core data, risk-scoring, and decision workflow.
Verification: Generated 1,000 records; loaded 1,000 records into SQLite; trained and saved the model; sample risk scorer returned 0.154; database lookup found ORD-0001 and four other customer orders; python -m unittest discover -s tests -v — 9 tests passed.
Issues/next steps: The 0.35 risk threshold is provisional and needs comparison. Add policy retrieval, end-to-end cases, interface, and complete README instructions.

Date: 2026-12-23 12:30
Task: Fix order-fact override, dependency version, launch command, and holiday clause
Changes: Item category, delivery days, and holiday status now come from the database; added an is_holiday_sale column and regenerated the CSV and database; removed those inputs from the form; pinned scikit-learn 1.10.0; holiday approvals after day 30 cite Section 4; updated tests and README. Changes were made by an AI assistant (Claude) at the candidate's request.
Files: src/agent_workflow.py, src/generate_data.py, src/database.py, src/decision_rules.py, src/app.py, data/returns.csv, data/returns.db, tests/, requirements.txt, README.md, AGENT.md
Reason: Stop request values from overriding stored order facts.
Verification: On Linux with Python 3.12, `python -m unittest discover -s tests -v` passed 20 tests; the app's default request for ORD-0001 was denied as a hygiene item.
Issues/next steps: The candidate must review the changes and verify them on macOS.

Date: 2026-12-23 12:40
Task: Close gaps against the assessment requirements
Changes: One consistent profile per customer; return ratio calculated from history; customer-grouped train/validation/test split; threshold changed from 0.35 to 0.50 using validation data; retrieval based on order facts; policy expanded; tool traces, sample cases and logs added; input validation; AGENT.md headings; README rewritten. Changes were made by an AI assistant (Claude) at the candidate's request.
Files: src/, tests/, data/, models/, logs/, policy.md, README.md, AGENT.md
Reason: Missing or weak items found when comparing the project with the assessment PDF.
Verification: 13 unit tests passed; 11/11 sample cases passed.
Bugs fixed: non-object requests crashed; a boolean claim amount was auto-approved; account age differed between orders of one customer.
Issues/next steps: Candidate to review the code, verify on macOS, and write the personal contribution statement.

Date: 2026-12-23 12:50
Task: Set up the project for VS Code
Changes: Added interpreter, debug, test, and setup-task settings, .gitignore, and README steps. Changes were made by an AI assistant (Claude) at the candidate's request.
Files: .vscode/, .gitignore, README.md, AGENT.md
Reason: Run and debug the project from VS Code.
Verification: On Linux, a fresh virtual environment installed requirements.txt and ran the tests, sample cases, and web app from a terminal. Not tested inside VS Code or on macOS.
Issues/next steps: Candidate to verify in VS Code on macOS.

Date: 2026-12-23 12:57
Task: Verify on macOS and write the contribution statement
Changes: README statement and .gitignore updated (command supplied by Claude, run by the candidate).
Files: README.md, AGENT.md, .gitignore
Reason: Record what the candidate built and checked.
Verification: On macOS, 13 tests and 11/11 sample cases passed; the web app approved ORD-0004.
Issues/next steps: Push to GitHub and prepare the demo. Times on earlier AI-written entries from 12:30 onward were estimates.
