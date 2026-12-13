"""Conversion d'un DFA en regex par un système d'équations d'Arden."""

from ...utils import RegularEquationSystem


class ArdenMixin:
    """Délègue la résolution des équations au solveur commun."""

    def to_regex_arden(self) -> str | None:
        """Retourne une regex équivalente en résolvant les équations du DFA.

        ``None`` désigne le langage vide. Le système résout tous les états,
        puis cette méthode extrait la solution de l'état initial.

        Complexity
        ----------
        O(|Q|³) opérations algébriques, avec une sortie potentiellement
        exponentielle en taille de l'automate.
        """
        system = RegularEquationSystem.from_dfa(self)
        return system.solve()[self.initial_state]
