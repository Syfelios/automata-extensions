"""Parcours du graphe des transitions d'un automate fini."""

from collections import deque
from collections.abc import Hashable, Iterator

from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA


class TraversalMixin:
    """Fournit les parcours en largeur et en profondeur sans état interne."""

    def _successors(self, state: Hashable) -> Iterator[Hashable]:
        """Énumère les destinations des arcs issus de ``state``.

        Les transitions epsilon d'un NFA sont des arcs ordinaires pour un
        parcours du graphe. Dans un GNFA, ``None`` désigne un arc absent.
        """
        paths = self.transitions.get(state, {})

        if isinstance(self, DFA):
            yield from paths.values()
        elif isinstance(self, NFA):
            for destinations in paths.values():
                yield from destinations
        elif isinstance(self, GNFA):
            for destination, regex in paths.items():
                if regex is not None:
                    yield destination

    def bfs(self) -> tuple[Hashable, ...]:
        """Parcourt les états atteignables depuis l'état initial en largeur.

        Returns
        -------
        tuple
            États dans l'ordre de leur première découverte. L'ordre entre
            destinations NFA d'un même ensemble n'est pas garanti.

        Complexity
        ----------
        O(|Q| + |E|) en temps et O(|Q|) en espace.
        """
        return self._bfs_from(self.initial_state)

    def _bfs_from(self, start: Hashable) -> tuple[Hashable, ...]:
        """Effectue le parcours en largeur depuis un état valide."""
        visited = {start}
        queue = deque([start])
        order = []

        while queue:
            state = queue.popleft()
            order.append(state)
            for destination in self._successors(state):
                if destination not in visited:
                    visited.add(destination)
                    queue.append(destination)

        return tuple(order)

    def reachable_states(self, state: Hashable) -> frozenset[Hashable]:
        """Retourne les états atteignables depuis ``state``, lui compris.

        Parameters
        ----------
        state
            État de départ du parcours.

        Returns
        -------
        frozenset
            États atteignables par zéro ou plusieurs transitions.

        Raises
        ------
        ValueError
            Si l'état de départ ne fait pas partie de l'automate.

        Complexity
        ----------
        O(|Q| + |E|) en temps et O(|Q|) en espace.
        """
        if state not in self.states:
            raise ValueError(f"État inconnu : {state!r}")
        return frozenset(self._bfs_from(state))

    def predecessor_states(self, state: Hashable) -> frozenset[Hashable]:
        """Retourne les prédécesseurs immédiats de ``state``.

        Parameters
        ----------
        state
            État dont on cherche les arcs entrants.

        Returns
        -------
        frozenset
            Sources des transitions qui mènent directement à cet état.

        Raises
        ------
        ValueError
            Si l'état ne fait pas partie de l'automate.

        Complexity
        ----------
        O(|Q| + |E|) en temps et O(|Q|) en espace.
        """
        if state not in self.states:
            raise ValueError(f"État inconnu : {state!r}")
        return frozenset(
            source
            for source in self.states
            if state in self._successors(source)
        )

    def dfs(self) -> tuple[Hashable, ...]:
        """Parcourt les états atteignables depuis l'état initial en profondeur.

        Returns
        -------
        tuple
            États dans l'ordre de leur première visite. L'ordre entre
            destinations NFA d'un même ensemble n'est pas garanti.

        Complexity
        ----------
        O(|Q| + |E|) en temps et O(|Q| + |E|) en espace pour la pile.
        """
        visited = set()
        stack = [self.initial_state]
        order = []

        while stack:
            state = stack.pop()
            if state in visited:
                continue
            visited.add(state)
            order.append(state)
            # La pile inverse l'ordre des arcs : le premier arc est visité
            # en premier, comme dans une version récursive du DFS.
            stack.extend(reversed(tuple(self._successors(state))))

        return tuple(order)

    def dfs_recursive(self) -> tuple[Hashable, ...]:
        """Parcourt récursivement les états depuis l'état initial.

        Returns
        -------
        tuple
            États dans l'ordre de leur première visite.

        Raises
        ------
        RecursionError
            Si la profondeur dépasse la limite de récursion Python ;
            ``dfs()`` reste disponible pour les grands automates.

        Complexity
        ----------
        O(|Q| + |E|) en temps et O(|Q|) sur la pile d'appels.
        """
        visited: set[Hashable] = set()
        order: list[Hashable] = []

        def visit(state: Hashable) -> None:
            visited.add(state)
            order.append(state)
            for destination in self._successors(state):
                if destination not in visited:
                    visit(destination)

        visit(self.initial_state)
        return tuple(order)
