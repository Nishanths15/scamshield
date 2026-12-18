# ScamShield

Real-time, pre-payment scam detection for UPI-style apps. ScamShield scores a payment
or collect request **before the user approves it**, then explains the risk in one plain
sentence in English, Tamil or Hindi.

> Status: Round 1 prototype. It runs end to end on **synthetic data**. Nothing here is a
> claim about real-world fraud performance. See [Limitations](#limitations).

Project document: [`docs/ScamShield_Project_Document.pdf`](docs/ScamShield_Project_Document.pdf)

Static demo (precomputed model outputs, no server needed): open [`docs/demo/index.html`](docs/demo/index.html) in a browser.

## What it does

| Scam pattern | How it is caught |
|---|---|
| Fake collect request ("approve to receive your refund") | Rule + model: collect request, new payee, refund/prize wording |
| Impersonation (fake bank, KYC, electricity, police, customs) | Rule + model: new payee, authority or pressure wording, large amount |
| Unusual behaviour with no obvious wording | LightGBM on amount vs. usual spend, payee age, time of day, request velocity, device change |

Every response contains a risk level (`low` / `medium` / `high`), an action (`allow`,
`warn`, `delay`, `block`), a headline, up to three reasons in the chosen language, and the
scoring latency.

## Screenshots

Captured from the running app (`uvicorn scamshield.api:app`). Scores are from a model trained on synthetic data.

| High risk (English) | High risk (Tamil) | High risk (Hindi) |
|---|---|---|
| ![High risk, English](docs/screenshots/02-high-risk-english.png) | ![High risk, Tamil](docs/screenshots/03-high-risk-tamil.png) | ![High risk, Hindi](docs/screenshots/04-high-risk-hindi.png) |

| Payment request | Medium risk | Low risk (allowed) |
|---|---|---|
| ![Payment request](docs/screenshots/01-payment-request.png) | ![Medium risk warning](docs/screenshots/05-medium-risk-warning.png) | ![Low risk, allowed](docs/screenshots/06-low-risk-allowed.png) |

## Architecture

```
request -> features -> text model (TF-IDF + logistic regression) -+
                    -> LightGBM risk model ----------------------+-> score = max(model, rule floors)
                    -> rules engine (known scam patterns) -------+        |
                                                                          v
                      reasons (LightGBM contributions + rules) -> templates (en/ta/hi) -> warning
```

- **One feature code path** (`scamshield/features.py`) is used for both training and serving.
- **Out-of-fold text scores** are used to train the risk model, so labels do not leak.
- **Cost-based threshold:** a missed scam is assumed to cost 50x a false alarm
  (`scamshield/config.py`); the warning threshold is tuned on validation data.
- **Explanations** come from LightGBM's built-in per-feature contributions
  (`pred_contrib=True`, SHAP-style), grouped into reason codes. No extra dependency.
- **Reviewed templates** instead of live machine translation, so warnings are predictable.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python -m scamshield.train        # generates synthetic data, trains, writes models/ and metrics
uvicorn scamshield.api:app --reload
```

Open http://localhost:8000 for the demo (mock payment app) or http://localhost:8000/docs for the API.

Or with Docker (trains during the build):

```bash
docker build -t scamshield . && docker run -p 8000:8000 scamshield
```

`make train`, `make serve`, `make test` and `make benchmark` are also available.

## API

```bash
curl -X POST localhost:8000/score -H 'Content-Type: application/json' -d '{
  "request_type": "collect", "amount": 4999, "avg_amount": 900,
  "payee_is_new": true, "payee_age_days": 1, "hour": 23, "velocity_1h": 2,
  "note": "refund approval - accept to receive", "lang": "en"
}'
```

| Endpoint | Purpose |
|---|---|
| `POST /score` | Score one request; `lang` is `en`, `ta` or `hi` |
| `GET /scenarios` | Demo scenarios used by the UI |
| `GET /health` | Liveness check |

## Results on the synthetic test set

Produced by `python -m scamshield.train` (full output in `models/metrics.json`).
Test split: 12,000 rows, about 6.4% labelled fraud.

| Metric | Value |
|---|---|
| Recall | 0.92 |
| Precision | 0.81 |
| False-positive rate | 1.5% |
| PR-AUC | 0.92 |
| ROC-AUC | 0.96 |
| Scoring latency (single request, local CPU) | p50 about 5 ms, p95 about 6 ms |

These numbers describe how well the model separates *our simulated* scams from *our
simulated* normal traffic. They say little about real UPI traffic.

## Using real data

1. Prepare a CSV with the columns produced by `scamshield/data.py`: `request_type`,
   `amount`, `avg_amount`, `payee_is_new`, `payee_age_days`, `hour`, `velocity_1h`,
   `device_changed`, `note`, `is_fraud`.
2. Train: `python -m scamshield.train --csv your_data.csv`.

Public datasets worth mapping onto this schema for benchmarking: PaySim, Bank Account Fraud
(NeurIPS 2022), IEEE-CIS Fraud Detection, and the UCI SMS Spam Collection (for the text model).
None of them contains UPI collect-request scams, which is why the synthetic generator exists.

## Project layout

```
scamshield/
  config.py      paths, features, cost assumptions, thresholds
  data.py        synthetic UPI-style request generator
  features.py    shared feature engineering
  text_model.py  scam-language classifier
  rules.py       transparent rules with score floors
  explain.py     model contributions -> reason codes
  messages.py    en / ta / hi warning templates
  engine.py      scoring pipeline
  train.py       training, threshold tuning, metrics
  api.py         FastAPI service (also serves web/)
  benchmark.py   latency check
web/index.html   mock payment app and warning sheet
tests/           pytest suite
docs/            project document (PDF)
```

## Limitations

- **Synthetic data.** Results will not transfer directly to production traffic.
- **Concept drift.** Scammers change wording and tactics; rules are easy to update, the model needs retraining.
- **Translations need review.** The Tamil and Hindi templates should be checked by native speakers.
- **No real bank integration.** The "payee age", "usual spend" and "device changed" inputs would come from the host app.
- **Privacy.** The service needs only minimal request features; store as little as possible.

## Roadmap

- [ ] Train and benchmark on a mapped public dataset
- [ ] Bank-side dashboard (flagged cases, trends, estimated money saved)
- [ ] Drift monitoring and a rules hot-reload
- [ ] More regional languages and native-speaker review
- [ ] Reporting hook for suspected mule accounts

## License

MIT
