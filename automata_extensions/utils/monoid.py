"""Monoïde syntaxique via les transformations du DFA minimal complet."""

from collections import deque
from collections.abc import Hashable, Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING, TypeAlias

if TYPE_CHECKING:
    from automata.fa.dfa import DFA

Transformation: TypeAlias = tuple[int, ...]


class SyntacticMonoid:
    """Transformations induites par les mots sur les états minimaux.

    Une transformation est un tuple d'indices. La multiplication ``u * v``
    signifie lire d'abord ``u`` puis ``v`` : ``(u * v)(q) = v(u(q))``.
    """

    def __init__(
        self,
        states: tuple[Hashable, ...],
        generators: Mapping[str, Transformation],
    ) -> None:
        self.states = tuple(states)
        if not self.states or len(set(self.states)) != len(self.states):
            raise ValueError("Le monoïde exige des états distincts et non vides")
        if any(
            not isinstance(symbol, str)
            or len(symbol) != 1
            or len(transformation) != len(self.states)
            or any(
                not isinstance(destination, int)
                or destination not in range(len(self.states))
                for destination in transformation
            )
            for symbol, transformation in generators.items()
        ):
            raise ValueError("Générateur de transformation invalide")
        self.generators = MappingProxyType(dict(generators))
        self.identity = tuple(range(len(states)))
        representatives: dict[Transformation, str] = {self.identity: ""}
        queue = deque([self.identity])

        while queue:
            current = queue.popleft()
            word = representatives[current]
            for symbol in sorted(self.generators):
                product = self._compose(current, self.generators[symbol])
                if product not in representatives:
                    representatives[product] = word + symbol
                    queue.append(product)

        self.elements = frozenset(representatives)
        self.representatives = MappingProxyType(representatives)

    @classmethod
    def from_dfa(cls, dfa: "DFA") -> "SyntacticMonoid":
        """Complète et minimise avant de calculer le monoïde de transition.

        Le monoïde de transition du DFA minimal complet est isomorphe au
        monoïde syntaxique du langage reconnu.
        """
        minimal = dfa.to_complete().minify()
        states = tuple(
            sorted(
                minimal.states,
                key=lambda state: (type(state).__name__, repr(state)),
            )
        )
        index = {state: position for position, state in enumerate(states)}
        generators = {
            symbol: tuple(
                index[minimal.transitions[state][symbol]] for state in states
            )
            for symbol in minimal.input_symbols
        }
        return cls(states, generators)

    @staticmethod
    def _compose(left: Transformation, right: Transformation) -> Transformation:
        return tuple(right[destination] for destination in left)

    def multiply(
        self, left: Transformation, right: Transformation
    ) -> Transformation:
        """Compose deux éléments selon la concaténation des mots."""
        if left not in self.elements or right not in self.elements:
            raise ValueError("Transformation absente du monoïde")
        return self._compose(left, right)

    def transformation(self, word: str) -> Transformation:
        """Retourne la transformation induite par ``word``."""
        if not isinstance(word, str):
            raise TypeError("Le mot doit être une chaîne")
        result = self.identity
        for symbol in word:
            if symbol not in self.generators:
                raise ValueError(f"Symbole inconnu : {symbol!r}")
            result = self._compose(result, self.generators[symbol])
        return result

    def __len__(self) -> int:
        """Nombre d'éléments du monoïde syntaxique."""
        return len(self.elements)
