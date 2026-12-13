"""États qui peuvent mener à un état final d'un automate fini."""

from collections import deque
from collections.abc import Hashable

from automata.fa.gnfa import GNFA


class CoaccessibilityMixin:
    """Calcule la coaccessibilité et les états utiles sans mutation."""

    def coaccessible_states(self) -> frozenset[Hashable]:
        """Retourne les états depuis lesquels un état final est atteignable.

        Returns
        -------
        frozenset
            États coaccessibles, y compris les états finaux eux-mêmes.

        Complexity
        ----------
        O(|Q| + |E|) en temps et en espace.

        Notes
        -----
        Construit les arcs inverses puis effectue un parcours en largeur
        depuis tous les états finaux. Le GNFA possède un seul ``final_state``.
        """
        predecessors: dict[Hashable, set[Hashable]] = {
            state: set() for state in self.states
        }
        for state in self.states:
            for destination in self._successors(state):
                predecessors[destination].add(state)

        finals = (
            {self.final_state} if isinstance(self, GNFA) else set(self.final_states)
        )
        visited = set(finals)
        queue = deque(finals)

        while queue:
            for predecessor in predecessors[queue.popleft()]:
                if predecessor not in visited:
                    visited.add(predecessor)
                    queue.append(predecessor)

        return frozenset(visited)

    def is_coaccessible(self, state: Hashable) -> bool:
        """Indique si ``state`` peut mener à un état final.

        Un état absent de l'automate renvoie ``False``.
        Complexité : O(|Q| + |E|) en temps et en espace.
        """
        return state in self.coaccessible_states()

    def useful_states(self) -> frozenset[Hashable]:
        """Retourne les états à la fois accessibles et coaccessibles.

        Returns
        -------
        frozenset
            Intersection des états accessibles et coaccessibles.

        Complexity
        ----------
        O(|Q| + |E|) en temps et en espace.
        """
        return self.accessible_states() & self.coaccessible_states()
