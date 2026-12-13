"""Émondage immuable des automates finis."""

from typing import Self

from automata.fa.gnfa import GNFA


class TrimMixin:
    """Retire les états inutiles en reconstruisant un automate du même type."""

    def is_trim(self) -> bool:
        """Indique si tous les états sont accessibles et coaccessibles.

        Returns
        -------
        bool
            ``True`` si l'ensemble des états est exactement l'ensemble
            des états utiles.

        Complexity
        ----------
        O(|Q| + |E|) en temps et en espace.
        """
        return self.states == self.useful_states()

    def trim(self) -> Self:
        """Construit un automate équivalent sans états inutiles évitables.

        Returns
        -------
        Self
            Nouvel automate du même type. Un DFA peut devenir partiel si
            des transitions menant à des états inutiles sont supprimées.

        Complexity
        ----------
        O(|Q| + |E|) en temps et en espace.

        Notes
        -----
        Si le langage est vide, aucun état n'est utile. Les constructeurs
        imposent néanmoins un état initial ; GNFA impose aussi un état
        final. Ces états obligatoires sont conservés, donc ``is_trim()``
        reste ``False`` dans ce cas selon la définition stricte.
        """
        useful = self.useful_states()
        if isinstance(self, GNFA):
            kept = useful or frozenset({self.initial_state, self.final_state})
        else:
            kept = useful or frozenset({self.initial_state})
        return self.subautomaton(kept)
