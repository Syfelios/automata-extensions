"""Résolution de systèmes d'équations rationnelles par le lemme d'Arden."""

from collections.abc import Hashable, Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING

from ..regex.expressions import EMPTY, _Literal, _concat, _parse, _render, _star, _union

if TYPE_CHECKING:
    from automata.fa.dfa import DFA


def solve_arden(loop: str | None, constant: str | None) -> str | None:
    """Retourne la plus petite solution de ``X = loop X | constant``.

    ``None`` représente le langage vide et ``()`` représente epsilon.
    La solution ``loop* constant`` est unique si epsilon n'appartient pas à
    ``loop`` ; sinon elle reste la plus petite solution.
    """
    return _render(_concat(_star(_parse(loop)), _parse(constant)))


class RegularEquationSystem:
    """Système ``X_i = B_i | ⋃ A_ij X_j`` à coefficients rationnels."""

    def __init__(
        self,
        coefficients: Mapping[Hashable, Mapping[Hashable, str | None]],
        constants: Mapping[Hashable, str | None],
    ) -> None:
        variables = frozenset(coefficients)
        if not variables or variables != frozenset(constants):
            raise ValueError(
                "Les variables des coefficients et constantes doivent coïncider"
            )
        if any(set(row) - variables for row in coefficients.values()):
            raise ValueError("Coefficient vers une variable inconnue")
        self.coefficients = MappingProxyType(
            {
                variable: MappingProxyType(dict(row))
                for variable, row in coefficients.items()
            }
        )
        self.constants = MappingProxyType(dict(constants))
        for row in self.coefficients.values():
            for expression in row.values():
                _parse(expression)
        for expression in self.constants.values():
            _parse(expression)

    @classmethod
    def from_dfa(cls, dfa: "DFA") -> "RegularEquationSystem":
        """Associe aux transitions les coefficients et aux finaux epsilon."""
        coefficients: dict[Hashable, dict[Hashable, str | None]] = {
            state: {} for state in dfa.states
        }
        for source, paths in dfa.transitions.items():
            for symbol, destination in paths.items():
                if len(symbol) != 1:
                    raise ValueError("Arden exige des symboles d'un caractère")
                previous = _parse(coefficients[source].get(destination))
                coefficients[source][destination] = _render(
                    _union(previous, _Literal(symbol))
                )
        constants = {
            state: "()" if state in dfa.final_states else None
            for state in dfa.states
        }
        return cls(coefficients, constants)

    def solve(self) -> dict[Hashable, str | None]:
        """Retourne la plus petite solution de chaque équation.

        Complexité : O(n³) opérations algébriques pour n variables ; la
        taille des expressions produites peut être exponentielle.
        """
        variables = sorted(
            self.coefficients, key=lambda item: (type(item).__name__, repr(item))
        )
        rows = {
            variable: {
                target: _parse(self.coefficients[variable].get(target))
                for target in variables
            }
            for variable in variables
        }
        constants = {
            variable: _parse(self.constants[variable]) for variable in variables
        }

        for pivot in variables:
            factor = _star(rows[pivot][pivot])
            rows[pivot][pivot] = EMPTY
            for target in variables:
                if target != pivot:
                    rows[pivot][target] = _concat(factor, rows[pivot][target])
            constants[pivot] = _concat(factor, constants[pivot])

            for source in variables:
                if source == pivot:
                    continue
                via_pivot = rows[source][pivot]
                rows[source][pivot] = EMPTY
                if via_pivot == EMPTY:
                    continue
                constants[source] = _union(
                    constants[source], _concat(via_pivot, constants[pivot])
                )
                for target in variables:
                    if target != pivot:
                        rows[source][target] = _union(
                            rows[source][target],
                            _concat(via_pivot, rows[pivot][target]),
                        )

        return {variable: _render(constants[variable]) for variable in variables}
