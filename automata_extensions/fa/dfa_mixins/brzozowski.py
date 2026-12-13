"""Minimisation des DFA par double renversement de Brzozowski."""

from typing import Self


class BrzozowskiMixin:
    """Construit un DFA minimal par deux renversements et déterminisations."""

    def brzozowski_minimize(self) -> Self:
        """Retourne un DFA minimal équivalent par l'algorithme de Brzozowski.

        Les deux passages ``reverse()`` puis ``determinize()`` conservent
        les classes étendues. Une dernière minimisation explicite assure
        le contrat du résultat sur les automates partiels et vides.

        Returns
        -------
        Self
            Nouvel ``ExtendedDFA`` minimal et équivalent.

        Complexity
        ----------
        Potentiellement exponentielle à cause des déterminisations.
        """
        return (
            self.reverse()
            .determinize()
            .reverse()
            .determinize()
            .minimize()
        )
