"""Lemme d'Arden et systèmes d'équations rationnelles."""

import pytest

from automata_extensions.fa import ExtendedNFA
from automata_extensions.utils import RegularEquationSystem, solve_arden


def test_single_arden_equation_and_nullable_loop() -> None:
    assert solve_arden("a", "b") == "a*b"
    assert solve_arden("()", "a") == "a"
    assert solve_arden("a", None) is None


def test_mutually_recursive_system_has_expected_language() -> None:
    system = RegularEquationSystem(
        coefficients={"X": {"Y": "a"}, "Y": {"X": "b"}},
        constants={"X": None, "Y": "()"},
    )

    solution = system.solve()
    x = ExtendedNFA.from_regex(solution["X"], input_symbols={"a", "b"})
    y = ExtendedNFA.from_regex(solution["Y"], input_symbols={"a", "b"})

    assert all(x.accepts_input(word) for word in ("a", "aba", "ababa"))
    assert not x.accepts_input("")
    assert y.accepts_input("")
    assert y.accepts_input("ba")
    assert system.solve() == solution
    assert system.coefficients["X"]["Y"] == "a"


def test_system_rejects_unknown_variables() -> None:
    with pytest.raises(ValueError, match="inconnue"):
        RegularEquationSystem({"X": {"Y": "a"}}, {"X": "()"})
