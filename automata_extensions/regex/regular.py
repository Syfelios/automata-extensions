"""Objet public pour les expressions régulières classiques."""

from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass

from .expressions import (
    _Expr,
    _concat,
    _derive,
    _nullable,
    _parse,
    _render,
    _star,
    _union,
)


@dataclass(frozen=True, init=False)
class RegularExpression:
    """Expression régulière immuable et son arbre syntaxique simplifié.

    La syntaxe est celle de ``automata-lib`` pour les opérateurs classiques :
    ``|``, concaténation, ``*``, ``+``, ``?`` et parenthèses. ``None`` représente
    le langage vide ; ``()`` représente epsilon. Les nœuds de ``ast`` sont
    immuables et partagés avec le calcul des dérivées.
    """

    ast: _Expr

    def __init__(self, expression: str | None) -> None:
        object.__setattr__(self, "ast", _parse(expression))

    @classmethod
    def _from_ast(cls, ast: _Expr) -> "RegularExpression":
        result = cls.__new__(cls)
        object.__setattr__(result, "ast", ast)
        return result

    def to_regex(self) -> str | None:
        """Retourne une expression normalisée, ou ``None`` pour le vide."""
        return _render(self.ast)

    def __str__(self) -> str:
        return self.to_regex() or "∅"

    def nullable(self) -> bool:
        """Indique si le mot vide appartient au langage."""
        return _nullable(self.ast)

    def derivative(self, symbol: str) -> "RegularExpression":
        """Calcule la dérivée de Brzozowski par une lettre.

        Le calcul est linéaire en taille de l'AST avant simplification.
        Des dérivées répétées peuvent produire de grands arbres.
        """
        if not isinstance(symbol, str) or len(symbol) != 1:
            raise ValueError("La dérivée exige une lettre unique")
        return type(self)._from_ast(_derive(self.ast, symbol))

    def simplify(self) -> "RegularExpression":
        """Retourne une copie sous forme algébrique canonique locale."""
        return type(self)._from_ast(self.ast)

    def union(self, other: "RegularExpression") -> "RegularExpression":
        """Retourne l'union des deux expressions."""
        self._require_expression(other)
        return type(self)._from_ast(_union(self.ast, other.ast))

    def concatenate(self, other: "RegularExpression") -> "RegularExpression":
        """Retourne la concaténation des deux expressions."""
        self._require_expression(other)
        return type(self)._from_ast(_concat(self.ast, other.ast))

    def star(self) -> "RegularExpression":
        """Retourne l'étoile de Kleene de l'expression."""
        return type(self)._from_ast(_star(self.ast))

    def to_nfa(self, alphabet: Iterable[str]):
        """Construit un NFA par la méthode de Thompson d'automata-lib."""
        from ..language import RegularLanguage

        return RegularLanguage.from_regex(self.to_regex(), alphabet).to_nfa()

    def to_dfa(self, alphabet: Iterable[str]):
        """Construit directement le DFA des dérivées accessibles.

        Les états sont les résiduels syntaxiques normalisés. Une transition
        par ``a`` mène à la dérivée par ``a`` ; un état est final s'il est
        nullable. Le nombre d'états peut être exponentiel.
        """
        from ..fa import ExtendedDFA

        symbols = frozenset(alphabet)
        if any(not isinstance(symbol, str) or len(symbol) != 1 for symbol in symbols):
            raise ValueError("L'alphabet doit contenir des lettres uniques")
        seen = {self.ast}
        queue = deque([self.ast])
        transitions: dict[_Expr, dict[str, _Expr]] = {}
        while queue:
            current = queue.popleft()
            outgoing = {}
            for symbol in symbols:
                target = _derive(current, symbol)
                outgoing[symbol] = target
                if target not in seen:
                    seen.add(target)
                    queue.append(target)
            transitions[current] = outgoing
        return ExtendedDFA(
            states=seen,
            input_symbols=symbols,
            transitions=transitions,
            initial_state=self.ast,
            final_states={state for state in seen if _nullable(state)},
        )

    @staticmethod
    def _require_expression(other: "RegularExpression") -> None:
        if not isinstance(other, RegularExpression):
            raise TypeError("Une RegularExpression est requise")
