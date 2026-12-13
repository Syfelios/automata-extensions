"""Composantes fortement connexes du graphe des transitions."""

from collections.abc import Hashable


class StronglyConnectedComponentsMixin:
    """Calcule les composantes par deux parcours itératifs de Kosaraju."""

    def strongly_connected_components(
        self,
    ) -> frozenset[frozenset[Hashable]]:
        """Retourne toutes les composantes fortement connexes.

        Les états inaccessibles et les composantes à un seul état sont inclus.

        Returns
        -------
        frozenset[frozenset]
            Partition des états en composantes fortement connexes.

        Complexity
        ----------
        O(|Q| + |E|) en temps et en espace.

        Notes
        -----
        Le premier DFS ordonne les fins de visite. Le second parcourt les
        arcs inversés dans l'ordre inverse pour construire chaque composante.
        """
        successors = {
            state: tuple(self._successors(state)) for state in self.states
        }
        predecessors: dict[Hashable, list[Hashable]] = {
            state: [] for state in self.states
        }
        for state, destinations in successors.items():
            for destination in destinations:
                predecessors[destination].append(state)

        visited: set[Hashable] = set()
        finish_order: list[Hashable] = []
        for start in self.states:
            if start in visited:
                continue
            visited.add(start)
            stack = [(start, iter(successors[start]))]

            while stack:
                state, paths = stack[-1]
                try:
                    destination = next(paths)
                except StopIteration:
                    finish_order.append(state)
                    stack.pop()
                    continue

                if destination not in visited:
                    visited.add(destination)
                    stack.append((destination, iter(successors[destination])))

        assigned: set[Hashable] = set()
        components: set[frozenset[Hashable]] = set()
        for start in reversed(finish_order):
            if start in assigned:
                continue
            component: set[Hashable] = set()
            stack = [start]
            assigned.add(start)

            while stack:
                state = stack.pop()
                component.add(state)
                for predecessor in predecessors[state]:
                    if predecessor not in assigned:
                        assigned.add(predecessor)
                        stack.append(predecessor)

            components.add(frozenset(component))

        return frozenset(components)

    def is_strongly_connected(self) -> bool:
        """Indique si tous les états appartiennent à une seule composante.

        Un automate à un seul état est fortement connexe, même sans boucle.

        Returns
        -------
        bool
            ``True`` si chaque état peut atteindre tous les autres.

        Complexity
        ----------
        O(|Q| + |E|) en temps et en espace.
        """
        return len(self.strongly_connected_components()) == 1
