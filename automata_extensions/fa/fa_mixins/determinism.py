"""Test de déterminisme pour les automates finis classiques."""

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


class DeterminismMixin:
    """Vérifie l'absence de choix et de transitions epsilon."""

    def is_deterministic(self) -> bool:
        """Indique si chaque symbole mène à au plus un état, sans epsilon.

        Un DFA est déterministe par construction. Un NFA peut être
        déterministe même s'il lui manque des transitions. Une transition
        epsilon non vide le rend non déterministe.

        Returns
        -------
        bool
            ``True`` si l'automate est déterministe.

        Raises
        ------
        TypeError
            Pour un GNFA, dont les arcs sont des expressions rationnelles.

        Complexity
        ----------
        O(|E|) en temps, O(1) en espace.
        """
        if isinstance(self, DFA):
            return True
        if isinstance(self, NFA):
            return all(
                not destinations if symbol == "" else len(destinations) <= 1
                for paths in self.transitions.values()
                for symbol, destinations in paths.items()
            )
        raise TypeError("is_deterministic() exige un DFA ou un NFA")
