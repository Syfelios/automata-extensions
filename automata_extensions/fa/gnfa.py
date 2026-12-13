"""GNFA étendu, compatible avec automata-lib 9.2.0."""

from automata.fa.gnfa import GNFA

from .fa import ExtendedFA


class ExtendedGNFA(ExtendedFA, GNFA):
    """GNFA doté de la couche commune de l'extension."""
