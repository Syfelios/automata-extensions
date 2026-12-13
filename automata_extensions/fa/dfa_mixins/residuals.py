"""Quotients de langage, classes de Myhill–Nerode et automate résiduel."""

from collections import deque
from collections.abc import Hashable
from typing import Self


class ResidualMixin:
    """Représente chaque quotient par un plus court mot témoin."""

    def _residual_structure(
        self,
    ) -> tuple[
        Self,
        dict[Hashable, frozenset[Hashable]],
        dict[frozenset[Hashable], str],
        dict[str, Hashable],
    ]:
        """Complète le DFA et parcourt les classes accessibles en largeur."""
        complete = self.complete()
        classes = complete.equivalent_state_classes()
        class_by_state = {
            state: equivalence_class
            for equivalence_class in classes
            for state in equivalence_class
        }
        representative_by_class = {}
        state_by_word = {}
        queue = deque([(complete.initial_state, "")])
        visited = {complete.initial_state}

        while queue:
            state, word = queue.popleft()
            equivalence_class = class_by_state[state]
            if equivalence_class not in representative_by_class:
                representative_by_class[equivalence_class] = word
                state_by_word[word] = state
            for symbol in sorted(complete.input_symbols):
                destination = complete.transitions[state][symbol]
                if destination not in visited:
                    visited.add(destination)
                    queue.append((destination, word + symbol))

        return complete, class_by_state, representative_by_class, state_by_word

    def myhill_nerode_classes(self) -> dict[str, Self]:
        """Retourne les classes de mots via leurs langages résiduels.

        Chaque clé est un plus court mot représentant une classe. La valeur
        est le DFA du quotient gauche correspondant. Le puits implicite d'un
        DFA partiel est inclus s'il est accessible par un mot.

        Returns
        -------
        dict[str, Self]
            Association mot témoin → automate du langage résiduel.

        Complexity
        ----------
        Dominée par le calcul des classes d'équivalence des états.
        """
        complete, _, _, state_by_word = self._residual_structure()
        return {
            word: complete.left_quotient(word)
            for word in state_by_word
        }

    def language_quotients(self) -> dict[str, Self]:
        """Alias pédagogique de ``myhill_nerode_classes()``."""
        return self.myhill_nerode_classes()

    def residual_automaton(self) -> Self:
        """Construit le DFA minimal des quotients gauches du langage.

        Les états sont les plus courts mots témoins. Une transition par
        ``a`` envoie le quotient ``w⁻¹L`` sur ``(wa)⁻¹L``.

        Returns
        -------
        Self
            Nouveau DFA étendu, complet et minimal.

        Complexity
        ----------
        Dominée par le calcul des classes d'équivalence des états.
        """
        complete, class_by_state, representatives, state_by_word = (
            self._residual_structure()
        )
        transitions = {
            word: {
                symbol: representatives[
                    class_by_state[complete.transitions[state][symbol]]
                ]
                for symbol in complete.input_symbols
            }
            for word, state in state_by_word.items()
        }
        finals = {
            word
            for word, state in state_by_word.items()
            if state in complete.final_states
        }
        return self.__class__(
            states=set(state_by_word),
            input_symbols=complete.input_symbols,
            transitions=transitions,
            initial_state="",
            final_states=finals,
        )
