# 📊 Budget Decision System

**Outil d'aide à la décision budgétaire** — sélectionne le portefeuille de projets qui maximise la marge sous contrainte de budget, en comparant plusieurs algorithmes d'optimisation.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![pytest](https://img.shields.io/badge/tests-pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)

> Projet réalisé dans le cadre du cursus d'Ingénierie Financière (Actuariat & Finance) à l'EMSI Tanger.
> *Conception d'un outil d'aide à la décision budgétaire : optimisation multi-objectif et analyse des préférences par utilité additive pour le pilotage de la marge.*

---

## 🎯 Problème

Une direction financière dispose d'un budget limité et d'un ensemble de projets candidats, chacun caractérisé par un **coût**, une **marge attendue** et un **niveau de risque**.
Quels projets financer pour **maximiser la marge** sans dépasser le budget, tout en maîtrisant le risque ?

Formellement, c'est un **problème de sac à dos 0/1** :

$$\max \sum_i m_i x_i \quad \text{s.c.} \quad \sum_i c_i x_i \le B, \quad x_i \in \{0,1\}$$

## ⚙️ Algorithmes implémentés

| Optimiseur | Principe | Optimalité | Complexité |
|---|---|---|---|
| **Knapsack (DP)** | Programmation dynamique 0/1 | ✅ Exacte | O(n · B) |
| **Greedy** | Tri par ratio marge / coût | ❌ Heuristique | O(n log n) |
| **Pareto** | Énumère les portefeuilles admissibles et élimine les solutions dominées | ✅ Front non dominé | O(2ⁿ) |
| **Monte Carlo** | Génère *k* portefeuilles aléatoires admissibles et conserve le meilleur | ❌ Stochastique | O(k · n) |

Les optimiseurs partagent un contrat commun (`BaseOptimizer`) et sont instanciés via une **fabrique** (`OptimizerFactory`) : ajouter un algorithme ne demande aucune modification du reste du code.

## 🏗️ Architecture

```text
app.py (Streamlit)   main.py (CLI)
          │              │
          └──────┬───────┘
                 ▼
     services/budget_service.py      ← orchestration métier
                 │
     ┌───────────┼──────────────────┐
     ▼           ▼                  ▼
repositories/  models/          optimizers/
(JSON → objets) (Project,        ├─ base_optimizer.py
                 Portfolio)      ├─ optimizer_factory.py
                                 └─ algorithms/
     validators/ (contrôle des       ├─ knapsack.py
      données d'entrée)              ├─ greedy.py
                                     ├─ pareto.py
                                     └─ monte_carlo.py
```

Principes appliqués : **Clean Architecture**, séparation interface / métier, principes **SOLID**, pattern **Strategy** + **Factory**, exceptions dédiées.

## 🚀 Démarrage rapide

```bash
git clone https://github.com/yussefnegotiumx-stack/BudgetDecisionSystem.git
cd BudgetDecisionSystem
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

**Tableau de bord web**

```bash
streamlit run app.py
```

**Interface console**

```bash
python main.py
```

**Tests**

```bash
pytest
```

## 📁 Données

Les projets sont décrits dans `data/projects.json` :

```json
{
  "project_id": "P001",
  "name": "Migration ERP",
  "approach": "Agile",
  "cost": 120000,
  "margin": 200000,
  "risk": 25
}
```

> Les données fournies sont **fictives** et servent uniquement à la démonstration.

## 🗺️ Feuille de route

- [ ] Optimiseur exact MILP avec **OR-Tools**
- [ ] Optimisation **lexicographique** et score d'**utilité additive** (préférences du décideur)
- [ ] Front de Pareto par méthode **ε-contrainte** et visualisation 3D
- [ ] Analyse de sensibilité sur le budget
- [ ] Déploiement sur Streamlit Community Cloud

## 👤 Auteur

**Mohamed Youssef Benchrif** — Élève ingénieur en Ingénierie Financière, EMSI Tanger
[LinkedIn](https://www.linkedin.com/in/mohamed-youssef-915796250/) · [GitHub](https://github.com/yussefnegotiumx-stack)
