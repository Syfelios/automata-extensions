"""Déterminisation des NFA par l'implémentation de automata-lib."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


class DeterminizationMixin:
    """Expose un DFA étendu construit par la méthode des sous-ensembles."""

    def determinize(self) -> "ExtendedDFA":
        """Retourne un DFA équivalent en conservant les noms des sous-ensembles.

        Returns
        -------
        ExtendedDFA
            DFA non minimisé, afin de montrer la construction pédagogique.

        Complexity
        ----------
        Potentiellement exponentielle en nombre d'états du NFA.

        Notes
        -----
        Délègue à ``DFA.from_nfa(..., retain_names=True, minify=False)``.
        """
        from ..dfa import ExtendedDFA

        return ExtendedDFA.from_nfa(self, retain_names=True, minify=False)

    def to_dfa(self) -> "ExtendedDFA":
        """Convertit le NFA en DFA étendu équivalent.

        Returns
        -------
        ExtendedDFA
            Même résultat que ``determinize()``.

        Complexity
        ----------
        Potentiellement exponentielle en nombre d'états du NFA.
        """
        return self.determinize()
