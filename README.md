# Return and Refund Decision System

Checks an e-commerce refund request and returns `auto_approve`,
`manual_review`, or `deny`, with a risk score, policy clause, reason, and
customer reply.

## How a request is handled

1. The input is validated. Bad input goes to manual review.
2. SQLite returns the order and the customer's other returns.
3. The ML model estimates abuse risk from 0.0 to 1.0.
4. TF-IDF retrieval ranks policy sections against the order's facts.
5. Python rules make the decision.

| Part | What it decides |
|---|---|
| Python rules | The final decision |
| ML model | Only a risk score. It can send a request to review, never approve or deny it by itself |
| Retrieval | Supplies policy context. It does not decide |
| LLM | None is used. Customer replies are fixed templates |

The cited clause is the section belonging to the rule that decided the
request. `retrieval_matched` shows whether retrieval also ranked that section
in its top 3 of 7. This is a loose check, and the rule values are written in
Python rather than read from the policy.

The request supplies only the order ID, refund amount, and return reason.
Other facts come from the database. `return_reason` is untrusted: it is never
executed or read as an instruction.

## Setup

Requires Python 3.12 or newer (needed by scikit-learn 1.10.0).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run in VS Code (macOS or Linux)

1. Open the project folder itself (File > Open Folder), and install the
   recommended Python extensions.
2. Terminal > Run Task > **Setup project**.
3. Command Palette > **Python: Select Interpreter** > `.venv`.
4. Open Run and Debug, pick **Web app**, and press F5.

## Run from the terminal

```bash
python -m streamlit run src/app.py               # web interface
python -m src.agent_workflow                     # example request
python -m src.agent_workflow your_request.json   # your own JSON request
python -m src.run_samples                        # sample cases and logs
python -m unittest discover -s tests -v          # tests
```

`run_samples` writes `logs/execution.log` and `logs/sample_outputs.json`.

## Rebuild data and model

```bash
python src/generate_data.py
python -m src.database
python -m src.train_model
```

## Model

A random forest trained on synthetic data: 1,000 returns from 200 customers.
Rows are split by customer into training (623), validation (168), and test
(209), so no customer appears in two splits.

### Threshold: 0.50

The threshold was chosen on validation data, assuming that a missed abusive
claim costs five times as much as sending a genuine customer to review.

| Threshold | Precision | Recall | Missed abuse | Genuine flagged | Cost |
|---|---|---|---|---|---|
| 0.20 | 0.22 | 0.96 | 1 | 94 | 99 |
| 0.35 | 0.37 | 0.96 | 1 | 45 | 50 |
| 0.50 | 0.38 | 0.96 | 1 | 43 | 48 |
| 0.60 | 0.38 | 0.81 | 5 | 36 | 61 |
| 0.70 | 0.36 | 0.48 | 14 | 23 | 93 |

Values from 0.35 to 0.50 perform almost the same. Raising it further misses
much more abuse.

### Test results at 0.50

- ROC AUC: 0.79
- Average precision: 0.45
- Precision: 0.43
- Recall: 0.88 (5 of 42 abusive cases missed)
- Genuine requests flagged: 49

More than half of flagged requests are genuine, which is why a high score
leads to human review rather than denial.

## Limitations

- Data is synthetic and abuse labels depend mainly on return ratio, so these
  metrics say nothing about real-world performance.
- Records have no dates, so return history includes all of a customer's
  returns, not only earlier ones.
- The refund amount is not checked against the amount paid.
- There is no customer login or check that the requester owns the order.

## AI tool disclosure

Claude (Anthropic) was used for guidance, documentation, and code. See
`AGENT.md`.

## What I personally built and verified

**Built with AI assistance.** I entered AI-drafted code for data generation,
the SQLite lookup, model training and risk scoring, the decision rules, and the
first nine decision tests into the project.

**Changed by Claude at my request.** Database-only order facts, history-based
return ratio, customer-grouped data splits, the 0.50 threshold, retrieval query,
expanded policy, input validation, tool traces and sample logs, the current
tests and documentation, and the VS Code setup.

**Verified by me on macOS.** All 13 tests and 11 sample cases passed, and the
web app approved order ORD-0004.
**Also verified by me.** I ran the current version on macOS: all 13 tests and
11 sample cases passed, and the web app worked.
