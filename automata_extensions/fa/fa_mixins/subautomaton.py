"""Construction immuable d'un sous-automate induit."""

from collections.abc import Hashable, Set
from typing import Self

from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA


class SubautomatonMixin:
    """Restreint les états et les transitions sans modifier l'automate."""

    def subautomaton(self, states: Set[Hashable]) -> Self:
        """Construit le sous-automate induit par ``states``.

        Parameters
        ----------
        states
            États à conserver. L'état initial est obligatoire ; le GNFA
            exige aussi son état final.

        Returns
        -------
        Self
            Nouvel automate du même type, avec les arcs vers les états
            supprimés retirés. Un DFA peut donc devenir partiel.

        Raises
        ------
        ValueError
            Si un état est inconnu ou si un état obligatoire manque.

        Complexity
        ----------
        O(|Q| × |Σ| + |E|) en temps et O(|Q| + |E|) en espace.
        """
        kept = frozenset(states)
        unknown = kept - self.states
        if unknown:
            raise ValueError(f"États inconnus : {unknown!r}")
        if self.initial_state not in kept:
            raise ValueError("L'état initial doit être conservé")
        if isinstance(self, GNFA) and self.final_state not in kept:
            raise ValueError("L'état final du GNFA doit être conservé")

        parameters = dict(self.input_parameters)
        if isinstance(self, GNFA):
            transitions = {
                state: {
                    destination: regex
                    for destination, regex in paths.items()
                    if destination in kept
                }
                for state, paths in self.transitions.items()
                if state in kept
            }
        elif isinstance(self, DFA):
            transitions = {
                state: {
                    symbol: destination
                    for symbol, destination in self.transitions[state].items()
                    if destination in kept
                }
                for state in kept
            }
            parameters["final_states"] = self.final_states & kept
            parameters["allow_partial"] = parameters["allow_partial"] or any(
                len(paths) < len(self.input_symbols)
                for paths in transitions.values()
            )
        elif isinstance(self, NFA):
            transitions = {
                state: {
                    symbol: remaining
                    for symbol, destinations in self.transitions[state].items()
                    if (remaining := destinations & kept)
                }
                for state in kept
            }
            parameters["final_states"] = self.final_states & kept
        else:
            raise TypeError("subautomaton() exige un DFA, NFA ou GNFA")

        parameters["states"] = kept
        parameters["transitions"] = transitions
        return self.__class__(**parameters)
