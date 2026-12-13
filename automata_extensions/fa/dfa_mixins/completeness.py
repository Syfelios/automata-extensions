"""Complétude d'un DFA et délégation à automata-lib pour la complétion."""

from collections.abc import Hashable
from typing import Self


class CompletenessMixin:
    """Ajoute les noms pédagogiques de la complétude aux DFA."""

    def is_complete(self) -> bool:
        """Indique si chaque état a une transition pour chaque symbole.

        Returns
        -------
        bool
            ``True`` si la fonction de transition est totale.

        Complexity
        ----------
        O(|Q| × |Σ|) en temps et O(1) en espace.
        """
        return all(
            symbol in self.transitions[state]
            for state in self.states
            for symbol in self.input_symbols
        )

    def complete(self, trap_state: Hashable | None = None) -> Self:
        """Retourne un DFA complet équivalent, sans modifier ``self``.

        Parameters
        ----------
        trap_state
            Nom facultatif de l'état puits ajouté. S'il est omis,
            ``automata-lib`` choisit un identifiant libre.

        Returns
        -------
        Self
            Nouvel ``ExtendedDFA``. Si l'automate est déjà complet,
            ``automata-lib`` en retourne une copie.

        Raises
        ------
        InvalidStateError
            Si ``trap_state`` désigne déjà un état et qu'un puits est requis.

        Complexity
        ----------
        O(|Q| × |Σ|) en temps et en espace.

        Notes
        -----
        Délègue à ``DFA.to_complete()`` de ``automata-lib==9.2.0``.
        """
        return self.to_complete(trap_state)
