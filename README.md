# Budget Decision System — Enterprise Edition

Fast Streamlit application for project portfolio allocation.

**[Live demo](https://budget-decision-system.streamlit.app/)**

![Executive overview of the Budget Decision System dashboard](assets/dashboard.png)

<sub>Executive overview with the bundled four-project sample dataset (illustrative data).</sub>

## Improvements

- Single, stable Streamlit entry point: no circular page imports.
- Optimization runs only after form submission.
- Session-cached portfolio data; JSON is not reread on every widget interaction.
- Excel/CSV import with validation, replace or merge/update modes.
- Exact sparse Knapsack without a dense budget-sized NumPy table.
- Incremental three-objective Pareto frontier: margin, risk and cost.
- Monte Carlo metadata sampling capped for responsive charts.
- Lightweight `st.dataframe` rendering instead of expensive Pandas Styler.
- Enterprise sidebar, executive dashboard and visible user profile.
- Atomic JSON writes and a stable repository-relative data path.

## Recommended Python

Python 3.12 (64-bit).

## Installation

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run

```bash
python -m streamlit run app.py
```

Console interface:

```bash
python main.py
```

Tests:

```bash
pytest -q
```

## Excel columns

Required:

- `project_id`
- `name`
- `approach`
- `cost`
- `margin`
- `risk`

Optional:

- `operational_load`

French aliases such as `Code`, `Nom`, `Approche`, `Coût`, `Marge`, `Risque` and `Charge opérationnelle` are recognized.
