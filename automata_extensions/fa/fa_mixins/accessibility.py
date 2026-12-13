"""Calcul des états accessibles dans un automate fini."""

from collections.abc import Hashable


class AccessibilityMixin:
    """Fournit les prédicats d'accessibilité sans modifier l'automate."""

    def accessible_states(self) -> frozenset[Hashable]:
        """Retourne les états atteignables depuis l'état initial, inclus.

        Le parcours en largeur suit aussi les transitions epsilon des NFA.
        Dans un GNFA, ``None`` signifie qu'il n'y a pas d'arc.
        Complexité : O(|Q| + |E|) en temps et O(|Q|) en espace.
        """
        return frozenset(self.bfs())

    def is_accessible(self, state: Hashable) -> bool:
        """Indique si ``state`` est atteignable depuis l'état initial.

        Un état absent de l'automate renvoie ``False``. Le résultat est
        obtenu par appartenance à l'ensemble des états accessibles.
        Complexité : O(|Q| + |E|) en temps et O(|Q|) en espace.
        """
        return state in self.accessible_states()
