"""Détection de cycles dans le graphe des transitions."""

from collections.abc import Hashable, Iterable


class CycleMixin:
    """Recherche les cycles par un DFS avec états actifs et terminés."""

    def _has_cycle_from_starts(self, starts: Iterable[Hashable]) -> bool:
        """Cherche un arc vers un état actif depuis les racines données."""
        active: set[Hashable] = set()
        finished: set[Hashable] = set()

        for start in starts:
            if start in finished:
                continue
            active.add(start)
            stack = [(start, iter(self._successors(start)))]

            while stack:
                state, successors = stack[-1]
                try:
                    destination = next(successors)
                except StopIteration:
                    active.remove(state)
                    finished.add(state)
                    stack.pop()
                    continue

                if destination in active:
                    return True
                if destination not in finished:
                    active.add(destination)
                    stack.append((destination, iter(self._successors(destination))))

        return False

    def has_cycle(self) -> bool:
        """Indique si une composante quelconque contient un cycle orienté.

        Un cycle inaccessible depuis l'état initial compte aussi.

        Returns
        -------
        bool
            ``True`` si au moins un cycle existe.

        Complexity
        ----------
        O(|Q| + |E|) en temps et O(|Q|) en espace.
        """
        return self._has_cycle_from_starts(self.states)

    def has_cycle_from(self, state: Hashable) -> bool:
        """Indique si un cycle est atteignable depuis ``state``.

        Parameters
        ----------
        state
            État de départ du parcours.

        Returns
        -------
        bool
            ``True`` si le sous-graphe atteignable contient un cycle.

        Raises
        ------
        ValueError
            Si ``state`` n'appartient pas à l'automate.

        Complexity
        ----------
        O(|Q| + |E|) en temps et O(|Q|) en espace.
        """
        if state not in self.states:
            raise ValueError(f"État inconnu : {state!r}")
        return self._has_cycle_from_starts((state,))
