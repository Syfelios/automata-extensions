"""Produit accessible de deux automates déterministes."""

from collections import deque
from typing import Self

from automata.fa.dfa import DFA


class ProductMixin:
    """Construit le produit des états de deux DFA de même alphabet."""

    def product(self, other: DFA) -> Self:
        """Retourne le DFA produit, dont le langage est l'intersection.

        Seuls les couples accessibles depuis les états initiaux sont créés.
        Une transition du produit existe si elle existe dans les deux DFA.

        Parameters
        ----------
        other
            Second DFA, défini sur le même alphabet.

        Returns
        -------
        Self
            Nouveau DFA dont les états et les transitions sont des couples.

        Raises
        ------
        TypeError
            Si ``other`` n'est pas un DFA.
        ValueError
            Si les alphabets des deux DFA diffèrent.

        Complexity
        ----------
        O(|R| × |Σ|) en temps et en espace, où R est l'ensemble des couples
        accessibles du produit.
        """
        if not isinstance(other, DFA):
            raise TypeError("product() exige un DFA comme second argument")
        if self.input_symbols != other.input_symbols:
            raise ValueError("Les deux DFA doivent avoir le même alphabet")

        initial = (self.initial_state, other.initial_state)
        states = {initial}
        queue = deque([initial])
        transitions = {}

        while queue:
            left, right = queue.popleft()
            paths = {}
            for symbol in self.input_symbols:
                if (
                    symbol in self.transitions[left]
                    and symbol in other.transitions[right]
                ):
                    destination = (
                        self.transitions[left][symbol],
                        other.transitions[right][symbol],
                    )
                    paths[symbol] = destination
                    if destination not in states:
                        states.add(destination)
                        queue.append(destination)
            transitions[(left, right)] = paths

        final_states = {
            (left, right)
            for left, right in states
            if left in self.final_states and right in other.final_states
        }
        return self.__class__(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states=final_states,
            allow_partial=self.allow_partial or other.allow_partial,
        )
