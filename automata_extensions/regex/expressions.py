"""Petite algèbre des expressions rationnelles classiques.

Le sous-ensemble syntaxique couvre l'union ``|``, la concaténation,
``*``, ``+``, ``?`` et les parenthèses. ``()`` représente epsilon et
``None`` représente le langage vide. L'intersection, le shuffle, les
classes de caractères et les répétitions bornées de automata-lib ne sont
pas interprétés ici.
"""

from dataclasses import dataclass
from typing import TypeAlias


@dataclass(frozen=True)
class _Empty:
    """Langage vide."""


@dataclass(frozen=True)
class _Epsilon:
    """Langage contenant seulement le mot vide."""


@dataclass(frozen=True)
class _Literal:
    symbol: str


@dataclass(frozen=True)
class _Union:
    terms: tuple["_Expr", ...]


@dataclass(frozen=True)
class _Concat:
    factors: tuple["_Expr", ...]


@dataclass(frozen=True)
class _Star:
    expression: "_Expr"


_Expr: TypeAlias = _Empty | _Epsilon | _Literal | _Union | _Concat | _Star

EMPTY = _Empty()
EPSILON = _Epsilon()
_SPECIAL = frozenset(r"\|()*+?.[]{}&^") | {" ", "\t"}
_UNSUPPORTED = frozenset(".[]{}&^") | {" ", "\t"}


def _union(*expressions: _Expr) -> _Expr:
    terms = []
    seen = set()
    for expression in expressions:
        candidates = expression.terms if isinstance(expression, _Union) else (expression,)
        for candidate in candidates:
            if candidate != EMPTY and candidate not in seen:
                terms.append(candidate)
                seen.add(candidate)
    if not terms:
        return EMPTY
    if len(terms) == 1:
        return terms[0]
    return _Union(tuple(terms))


def _concat(*expressions: _Expr) -> _Expr:
    factors = []
    for expression in expressions:
        if expression == EMPTY:
            return EMPTY
        if expression == EPSILON:
            continue
        if isinstance(expression, _Concat):
            factors.extend(expression.factors)
        else:
            factors.append(expression)
    if not factors:
        return EPSILON
    if len(factors) == 1:
        return factors[0]
    return _Concat(tuple(factors))


def _star(expression: _Expr) -> _Expr:
    if expression in (EMPTY, EPSILON):
        return EPSILON
    if isinstance(expression, _Star):
        return expression
    return _Star(expression)


class _Parser:
    """Analyseur récursif de l'union, la concaténation et les répétitions."""

    def __init__(self, source: str) -> None:
        self.source = source
        self.position = 0

    def parse(self) -> _Expr:
        expression = self._parse_union()
        if self.position != len(self.source):
            raise ValueError("Syntaxe regex invalide : parenthèse inattendue")
        return expression

    def _peek(self) -> str | None:
        if self.position == len(self.source):
            return None
        return self.source[self.position]

    def _parse_union(self) -> _Expr:
        expression = self._parse_concat()
        while self._peek() == "|":
            self.position += 1
            expression = _union(expression, self._parse_concat())
        return expression

    def _parse_concat(self) -> _Expr:
        factors = []
        while self._peek() not in (None, ")", "|"):
            factors.append(self._parse_repeat())
        return _concat(*factors)

    def _parse_repeat(self) -> _Expr:
        expression = self._parse_atom()
        while self._peek() in ("*", "+", "?"):
            operator = self._peek()
            self.position += 1
            if operator == "*":
                expression = _star(expression)
            elif operator == "+":
                expression = _concat(expression, _star(expression))
            else:
                expression = _union(EPSILON, expression)
        return expression

    def _parse_atom(self) -> _Expr:
        symbol = self._peek()
        if symbol == "(":
            self.position += 1
            expression = self._parse_union()
            if self._peek() != ")":
                raise ValueError("Syntaxe regex invalide : parenthèse manquante")
            self.position += 1
            return expression
        if symbol == "\\":
            self.position += 1
            symbol = self._peek()
            if symbol is None or symbol not in _SPECIAL:
                raise ValueError("Syntaxe regex non prise en charge : échappement")
            self.position += 1
            return _Literal(symbol)
        if symbol in _UNSUPPORTED or symbol in ("*", "+", "?"):
            raise ValueError(f"Syntaxe regex non prise en charge : {symbol!r}")
        if symbol is None or symbol in (")", "|"):
            raise ValueError("Syntaxe regex invalide")
        self.position += 1
        return _Literal(symbol)


def _parse(source: str | None) -> _Expr:
    if source is None:
        return EMPTY
    if not isinstance(source, str):
        raise TypeError("Une expression rationnelle doit être une chaîne ou None")
    return _Parser(source).parse()


def _nullable(expression: _Expr) -> bool:
    """Indique si le mot vide appartient au langage de l'expression."""
    if expression == EMPTY:
        return False
    if expression == EPSILON:
        return True
    if isinstance(expression, _Literal):
        return False
    if isinstance(expression, _Union):
        return any(_nullable(term) for term in expression.terms)
    if isinstance(expression, _Concat):
        return all(_nullable(factor) for factor in expression.factors)
    return True  # Une étoile contient toujours epsilon.


def _derive(expression: _Expr, symbol: str) -> _Expr:
    """Applique récursivement les règles de dérivation de Brzozowski."""
    if expression in (EMPTY, EPSILON):
        return EMPTY
    if isinstance(expression, _Literal):
        return EPSILON if expression.symbol == symbol else EMPTY
    if isinstance(expression, _Union):
        return _union(*(_derive(term, symbol) for term in expression.terms))
    if isinstance(expression, _Concat):
        result = EMPTY
        for index, factor in enumerate(expression.factors):
            result = _union(
                result,
                _concat(
                    _derive(factor, symbol),
                    *expression.factors[index + 1 :],
                ),
            )
            if not _nullable(factor):
                break
        return result
    return _concat(_derive(expression.expression, symbol), expression)


def _render(expression: _Expr) -> str | None:
    """Écrit l'AST dans la syntaxe regex de automata-lib."""
    if expression == EMPTY:
        return None
    if expression == EPSILON:
        return "()"
    if isinstance(expression, _Literal):
        if expression.symbol in _SPECIAL:
            return "\\" + expression.symbol
        return expression.symbol
    if isinstance(expression, _Union):
        return "|".join(_render(term) for term in expression.terms)
    if isinstance(expression, _Concat):
        return "".join(
            f"({_render(factor)})" if isinstance(factor, _Union) else _render(factor)
            for factor in expression.factors
        )
    inner = _render(expression.expression)
    if isinstance(expression.expression, (_Union, _Concat)):
        inner = f"({inner})"
    return f"{inner}*"


def derivative(expression: str | None, symbol: str) -> str | None:
    """Calcule la dérivée de Brzozowski par une seule lettre.

    L'expression retournée reconnaît les mots ``x`` tels que ``symbol + x``
    appartient au langage initial. ``None`` représente le langage vide et
    ``()`` le mot vide. Les opérateurs pris en charge sont ``|``, la
    concaténation, ``*``, ``+``, ``?`` et les parenthèses.

    Parameters
    ----------
    expression
        Expression rationnelle classique, ou ``None`` pour le langage vide.
    symbol
        Lettre unique par laquelle on dérive.

    Returns
    -------
    str ou None
        Nouvelle expression, compatible avec ``NFA.from_regex()``.

    Raises
    ------
    ValueError
        Pour une lettre invalide ou une syntaxe non prise en charge.

    Complexity
    ----------
    Linéaire en taille de l'AST avant simplification ; la taille de la
    sortie peut croître avec des dérivations répétées.
    """
    if not isinstance(symbol, str) or len(symbol) != 1:
        raise ValueError("La dérivée exige un symbole unique")
    return _render(_derive(_parse(expression), symbol))
