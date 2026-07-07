"""
backend/optimizers/exceptions.py
==========================================
Exceptions métier dédiées aux optimiseurs.

Pourquoi ce fichier existe :
    Réutiliser des exceptions builtin (ex: `MemoryError`) pour signaler
    des refus métier (« ce problème dépasse nos seuils configurés »)
    crée une ambiguïté pour l'appelant : un `except MemoryError` peut
    signifier soit une vraie saturation mémoire du processus, soit un
    refus contrôlé de l'algorithme. Ces deux cas appellent des réactions
    très différentes (alerte infra vs. fallback algorithmique), d'où la
    nécessité de les distinguer par le type d'exception.
"""

from __future__ import annotations


class OptimizerError(Exception):
    """Classe de base pour toutes les erreurs métier levées par un optimizer."""


class InvalidInputError(OptimizerError, ValueError):
    """
    Entrée invalide fournie à l'optimizer (poids négatif, capacité
    négative, item malformé, etc.).

    Hérite aussi de `ValueError` pour rester compatible avec du code
    appelant existant qui ferait `except ValueError`.
    """


class ProblemTooLargeError(OptimizerError):
    """
    Le problème dépasse les seuils de ressources configurés
    (ex: grille de programmation dynamique trop volumineuse).

    Ce n'est PAS une erreur système : c'est un refus contrôlé.
    L'appelant (BudgetService) est censé réagir en dégradant la
    stratégie (ex: bascule vers GreedyOptimizer), pas en traitant
    cela comme une panne infrastructure.
    """