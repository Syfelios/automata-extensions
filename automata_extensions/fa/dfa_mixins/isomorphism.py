"""Isomorphisme des DFA : même automate après renommage des états."""

from collections import Counter
from collections.abc import Hashable

from automata.fa.dfa import DFA


class IsomorphismMixin:
    """Compare la structure complète de deux DFA sans modifier leurs états."""

    def is_isomorphic(self, other: DFA) -> bool:
        """Teste l'existence d'une bijection préservant le DFA.

        La bijection préserve l'état initial, les états finaux et chaque
        transition étiquetée, y compris celles des états inaccessibles.
        Une transition absente dans un DFA partiel doit rester absente.

        Parameters
        ----------
        other
            DFA à comparer, sur le même alphabet.

        Returns
        -------
        bool
            ``True`` si les deux automates sont identiques à un renommage
            des états près.

        Raises
        ------
        TypeError
            Si ``other`` n'est pas un DFA.

        Complexity
        ----------
        O(|Q|! × |Q| × |Σ|) au pire en temps, O(|Q|²) en espace.
        Les signatures des états écartent d'abord beaucoup de cas.
        """
        if not isinstance(other, DFA):
            raise TypeError("is_isomorphic() exige un DFA")
        if self.input_symbols != other.input_symbols:
            return False
        if len(self.states) != len(other.states):
            return False
        if len(self.final_states) != len(other.final_states):
            return False

        alphabet = tuple(sorted(self.input_symbols))

        def signatures(dfa: DFA) -> dict[Hashable, tuple]:
            incoming = {state: Counter() for state in dfa.states}
            for paths in dfa.transitions.values():
                for symbol, destination in paths.items():
                    incoming[destination][symbol] += 1
            return {
                state: (
                    state in dfa.final_states,
                    frozenset(dfa.transitions[state]),
                    tuple(incoming[state][symbol] for symbol in alphabet),
                )
                for state in dfa.states
            }

        left_signatures = signatures(self)
        right_signatures = signatures(other)
        if Counter(left_signatures.values()) != Counter(right_signatures.values()):
            return False
        if (
            left_signatures[self.initial_state]
            != right_signatures[other.initial_state]
        ):
            return False

        candidates = {
            state: tuple(
                other_state
                for other_state in other.states
                if left_signatures[state] == right_signatures[other_state]
            )
            for state in self.states
        }
        mapping = {self.initial_state: other.initial_state}
        reverse = {other.initial_state: self.initial_state}

        def consistent() -> bool:
            for state, other_state in mapping.items():
                for symbol, destination in self.transitions[state].items():
                    other_destination = other.transitions[other_state][symbol]
                    if (
                        destination in mapping
                        and mapping[destination] != other_destination
                    ):
                        return False
                    if (
                        other_destination in reverse
                        and reverse[other_destination] != destination
                    ):
                        return False
            return True

        def search() -> bool:
            if not consistent():
                return False
            if len(mapping) == len(self.states):
                return True

            state = min(
                (state for state in self.states if state not in mapping),
                key=lambda state: sum(
                    candidate not in reverse for candidate in candidates[state]
                ),
            )
            for candidate in candidates[state]:
                if candidate in reverse:
                    continue
                mapping[state] = candidate
                reverse[candidate] = state
                if search():
                    return True
                del mapping[state]
                del reverse[candidate]
            return False

        return search()
