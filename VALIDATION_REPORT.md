# Validation report

## Automated checks

- Python syntax compilation: passed for `app.py`, `main.py`, and all backend modules.
- Pytest suite: 10 passed.
- Streamlit AppTest: all four navigation views load without exceptions.
- Optimization form: submits and produces a recommendation without exceptions.
- Streamlit health endpoint: returned `ok` on a local headless server.
- Console application: starts and exits normally.

## Local benchmark on the included four-project dataset

Budget: EUR 300,000; risk aversion: 0.25.

| Algorithm | Approximate runtime | Selected projects | Actual margin |
|---|---:|---|---:|
| Exact Knapsack | 0.09 ms | P001, P003 | EUR 460,000 |
| Greedy | 0.03 ms | P001, P002, P004 | EUR 445,000 |
| Pareto | 0.12 ms | P001, P003 | EUR 460,000 |
| Monte Carlo, 3,000 iterations | 4.65 ms | P001, P003 | EUR 460,000 |

Timings are environment-specific and intended only as a regression check.
