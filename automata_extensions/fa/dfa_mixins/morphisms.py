"""Morphismes et projections d'automates déterministes."""

from collections.abc import Hashable, Mapping
from typing import Self

from automata.fa.dfa import DFA


class DFAMorphismMixin:
    """Contrôle une application d'états préservant le langage."""

    def is_morphism_to(
        self, other: DFA, mapping: Mapping[Hashable, Hashable]
    ) -> bool:
        """Teste un morphisme fort entre DFA de même alphabet.

        L'application est totale, préserve l'état initial, la finalité dans
        les deux sens et commute avec chaque transition. Sur des DFA
        partiels, l'absence d'une transition doit aussi être préservée.
        """
        if not isinstance(other, DFA) or self.input_symbols != other.input_symbols:
            return False
        if set(mapping) != set(self.states):
            return False
        if any(target not in other.states for target in mapping.values()):
            return False
        if mapping[self.initial_state] != other.initial_state:
            return False

        for state in self.states:
            image = mapping[state]
            if (state in self.final_states) != (image in other.final_states):
                return False
            for symbol in self.input_symbols:
                source_path = self.transitions[state]
                target_path = other.transitions[image]
                if (symbol in source_path) != (symbol in target_path):
                    return False
                if (
                    symbol in source_path
                    and mapping[source_path[symbol]] != target_path[symbol]
                ):
                    return False
        return True

    def project_states(self, mapping: Mapping[Hashable, Hashable]) -> Self:
        """Fusionne les états selon une application compatible.

        Parameters
        ----------
        mapping
            Application totale depuis les états vers les noms des classes.

        Returns
        -------
        Self
            Nouveau DFA quotient, de même langage.

        Raises
        ------
        ValueError
            Si l'application manque un état ou fusionne des comportements
            incompatibles.

        Complexity
        ----------
        O(|Q| × |Σ|) en temps et en espace.
        """
        if set(mapping) != set(self.states):
            raise ValueError("La projection doit associer chaque état")

        groups: dict[Hashable, list[Hashable]] = {}
        for state, image in mapping.items():
            groups.setdefault(image, []).append(state)

        transitions = {}
        finals = set()
        for image, states in groups.items():
            representative = states[0]
            if representative in self.final_states:
                finals.add(image)
            reference = {
                symbol: mapping[destination]
                for symbol, destination in self.transitions[representative].items()
            }
            for state in states[1:]:
                mapped_paths = {
                    symbol: mapping[destination]
                    for symbol, destination in self.transitions[state].items()
                }
                if (
                    (state in self.final_states)
                    != (representative in self.final_states)
                    or mapped_paths != reference
                ):
                    raise ValueError("États incompatibles dans une même classe")
            transitions[image] = reference

        result = self.__class__(
            states=set(groups),
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=mapping[self.initial_state],
            final_states=finals,
            allow_partial=self.allow_partial,
        )
        return result
