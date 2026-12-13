"""Utilitaires partagés de l'extension."""

from .equations import RegularEquationSystem, solve_arden
from .monoid import SyntacticMonoid

__all__ = ["RegularEquationSystem", "solve_arden", "SyntacticMonoid"]
