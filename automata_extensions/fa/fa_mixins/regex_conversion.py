"""Conversion des automates finis en expressions régulières."""

from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA


class RegexConversionMixin:
    """Délègue l'élimination d'états aux GNFA de automata-lib."""

    def to_regex(self) -> str | None:
        """Retourne une expression régulière équivalente à l'automate.

        Returns
        -------
        str ou None
            Expression dans la syntaxe de ``automata-lib`` ; ``None`` si
            le GNFA n'a aucun chemin acceptant.

        Complexity
        ----------
        Potentiellement exponentielle lors de l'élimination d'états.

        Notes
        -----
        Convertit DFA/NFA en GNFA puis utilise ``GNFA.to_regex()``. Pour
        un GNFA déjà construit, appelle directement sa méthode d'origine.
        """
        from ..gnfa import ExtendedGNFA

        if isinstance(self, GNFA):
            return GNFA.to_regex(self)
        if isinstance(self, DFA):
            gnfa = ExtendedGNFA.from_dfa(self)
        elif isinstance(self, NFA):
            gnfa = ExtendedGNFA.from_nfa(self)
        else:
            raise TypeError("to_regex() exige un DFA, NFA ou GNFA")
        return GNFA.to_regex(gnfa)
