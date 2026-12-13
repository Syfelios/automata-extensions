"""NFA étendu, compatible avec automata-lib 9.2.0."""

from automata.fa.nfa import NFA

from .fa import ExtendedFA
from .nfa_mixins.determinization import DeterminizationMixin
from .nfa_mixins.epsilon import EpsilonMixin


class ExtendedNFA(EpsilonMixin, DeterminizationMixin, ExtendedFA, NFA):
    """NFA doté de la couche commune et des conversions epsilon/DFA."""
