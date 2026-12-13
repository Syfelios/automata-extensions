"""Mélange de deux langages reconnus par des automates finis."""

from collections import deque
from collections.abc import Hashable

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


class ShuffleMixin:
    """Construit le mélange (entrelacement) de deux langages."""

    def shuffle(self, other: DFA | NFA) -> NFA:
        """Retourne un NFA pour tous les entrelacements de deux mots acceptés.

        Chaque état est un couple d'états sources. Une transition avance dans
        un seul des deux automates ; les transitions epsilon sont conservées.
        Seuls les couples atteignables sont construits. La complexité est
        O(|Q1| |Q2| (|Σ1| + |Σ2|)) dans le pire cas.

        Raises
        ------
        TypeError
            Si l'un des opérandes n'est ni un DFA ni un NFA.
        """
        from ..nfa import ExtendedNFA

        if not isinstance(self, (DFA, NFA)) or not isinstance(other, (DFA, NFA)):
            raise TypeError("shuffle() exige deux DFA ou NFA")

        start = (self.initial_state, other.initial_state)
        seen: set[tuple[Hashable, Hashable]] = {start}
        queue = deque([start])
        transitions: dict[
            tuple[Hashable, Hashable], dict[str, set[tuple[Hashable, Hashable]]]
        ] = {}

        def moves(automaton: DFA | NFA, state: Hashable):
            for symbol, targets in automaton.transitions[state].items():
                destinations = (targets,) if isinstance(automaton, DFA) else targets
                for target in destinations:
                    yield symbol, target

        while queue:
            left, right = pair = queue.popleft()
            outgoing: dict[str, set[tuple[Hashable, Hashable]]] = {}
            for symbol, target in moves(self, left):
                outgoing.setdefault(symbol, set()).add((target, right))
            for symbol, target in moves(other, right):
                outgoing.setdefault(symbol, set()).add((left, target))
            transitions[pair] = outgoing
            for targets in outgoing.values():
                for target in targets - seen:
                    seen.add(target)
                    queue.append(target)

        return ExtendedNFA(
            states=seen,
            input_symbols=self.input_symbols | other.input_symbols,
            transitions=transitions,
            initial_state=start,
            final_states={
                pair
                for pair in seen
                if pair[0] in self.final_states and pair[1] in other.final_states
            },
        )
