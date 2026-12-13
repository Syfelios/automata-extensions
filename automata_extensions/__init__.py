"""Extensions pédagogiques de la bibliothèque automata-lib."""

from .fa import ExtendedDFA, ExtendedFA, ExtendedGNFA, ExtendedNFA
from .language import RegularLanguage

__all__ = ["ExtendedFA", "ExtendedDFA", "ExtendedNFA", "ExtendedGNFA", "RegularLanguage"]
