"""Distinguabilité et équivalence des états d'un DFA."""

from collections.abc import Hashable
from itertools import combinations


class StateEquivalenceMixin:
    """Calcule les classes d'états ayant le même langage résiduel."""

    def distinguishable_state_pairs(
        self,
    ) -> frozenset[frozenset[Hashable]]:
        """Retourne les paires d'états séparables par un mot.

        La table est initialisée avec les paires dont un seul état est final.
        Une paire devient distinguable si une lettre mène à une paire déjà
        distinguable. Pour un DFA partiel, un état puits rejetant est ajouté
        à une copie de l'automate avant le calcul.

        Returns
        -------
        frozenset[frozenset]
            Paires non ordonnées d'états d'origine distinguables.

        Complexity
        ----------
        O(|Q|⁴ × |Σ|) au pire en temps, O(|Q|²) en espace.
        """
        dfa = self.to_complete() if self.allow_partial else self
        pairs = {
            frozenset((left, right))
            for left, right in combinations(dfa.states, 2)
        }
        distinguished = {
            pair
            for pair in pairs
            if len(pair & dfa.final_states) == 1
        }
        remaining = pairs - distinguished

        while remaining:
            newly_distinguished = set()
            for pair in remaining:
                left, right = tuple(pair)
                if any(
                    frozenset(
                        (
                            dfa.transitions[left][symbol],
                            dfa.transitions[right][symbol],
                        )
                    )
                    in distinguished
                    for symbol in dfa.input_symbols
                ):
                    newly_distinguished.add(pair)
            if not newly_distinguished:
                break
            distinguished.update(newly_distinguished)
            remaining.difference_update(newly_distinguished)

        return frozenset(
            pair for pair in distinguished if pair <= self.states
        )

    def equivalent_state_classes(
        self,
    ) -> frozenset[frozenset[Hashable]]:
        """Regroupe les états qui acceptent les mêmes suffixes.

        Tous les états d'origine sont pris en compte, même les inaccessibles.
        Chaque classe correspond à un même langage résiduel.

        Returns
        -------
        frozenset[frozenset]
            Partition des états d'origine par équivalence à droite.

        Complexity
        ----------
        Dominée par ``distinguishable_state_pairs()``.
        """
        distinguished = self.distinguishable_state_pairs()
        remaining = set(self.states)
        classes = set()

        while remaining:
            representative = remaining.pop()
            equivalent = {representative}
            for state in remaining:
                if frozenset((representative, state)) not in distinguished:
                    equivalent.add(state)
            remaining.difference_update(equivalent)
            classes.add(frozenset(equivalent))

        return frozenset(classes)
