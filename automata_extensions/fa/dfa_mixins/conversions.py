"""Conversions propres aux DFA."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


class DFAConversionsMixin:
    """Expose les conversions DFA vers NFA et le renversement."""

    def to_nfa(self) -> "ExtendedNFA":
        """Retourne un NFA étendu équivalent au DFA.

        Returns
        -------
        ExtendedNFA
            Copie non déterministe du même langage.

        Complexity
        ----------
        Celle de ``NFA.from_dfa()`` de automata-lib.
        """
        from ..nfa import ExtendedNFA

        return ExtendedNFA.from_dfa(self)

    def reverse(self) -> "ExtendedNFA":
        """Retourne un NFA reconnaissant le miroir du langage du DFA.

        Returns
        -------
        ExtendedNFA
            Automate dont les mots sont les mots d'origine renversés.

        Complexity
        ----------
        Celle de ``NFA.from_dfa()`` puis de ``NFA.reverse()``.
        """
        nfa = self.to_nfa()
        return nfa.reverse()
