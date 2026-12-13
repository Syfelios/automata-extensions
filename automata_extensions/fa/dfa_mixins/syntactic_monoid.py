"""Construction du monoïde syntaxique d'un langage régulier."""

from ...utils.monoid import SyntacticMonoid


class SyntacticMonoidMixin:
    """Expose le monoïde de transition du DFA minimal complet."""

    def syntactic_monoid(self) -> SyntacticMonoid:
        """Retourne le monoïde syntaxique du langage reconnu.

        Les transformations sont construites par fermeture des générateurs
        associés aux lettres. Le DFA d'origine n'est pas modifié.

        Complexity
        ----------
        O(|M| × |Σ| × |Q|) après minimisation, avec |M| ≤ |Q|^|Q|.
        """
        return SyntacticMonoid.from_dfa(self)
