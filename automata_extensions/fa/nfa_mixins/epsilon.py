"""Fermeture epsilon et suppression des transitions epsilon des NFA."""

from collections import deque
from collections.abc import Hashable
from typing import Self


class EpsilonMixin:
    """Fournit les opérations liées aux transitions epsilon des NFA."""

    def epsilon_closure(
        self, states: Hashable | set[Hashable] | frozenset[Hashable] | list[Hashable]
    ) -> frozenset[Hashable]:
        """Retourne les états atteignables par zéro ou plusieurs arcs epsilon.

        Parameters
        ----------
        states
            Un état, ou un ensemble/liste d'états de départ.

        Returns
        -------
        frozenset
            Fermeture epsilon des états donnés.

        Raises
        ------
        ValueError
            Si un état de départ n'appartient pas à l'automate.

        Complexity
        ----------
        O(|Q| + |Eε|) en temps et O(|Q|) en espace.
        """
        if isinstance(states, (set, frozenset, list)):
            initial = set(states)
        else:
            initial = {states}
        unknown = initial - self.states
        if unknown:
            raise ValueError(f"États inconnus : {unknown!r}")

        visited = set(initial)
        queue = deque(initial)
        while queue:
            state = queue.popleft()
            for destination in self.transitions.get(state, {}).get("", frozenset()):
                if destination not in visited:
                    visited.add(destination)
                    queue.append(destination)
        return frozenset(visited)

    def eliminate_epsilon(self) -> Self:
        """Retourne un NFA équivalent sans transitions epsilon.

        Returns
        -------
        Self
            Nouvel automate du même type.

        Complexity
        ----------
        Celle de ``NFA.eliminate_lambda()`` de ``automata-lib==9.2.0``.
        """
        return self.eliminate_lambda()
