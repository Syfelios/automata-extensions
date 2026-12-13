"""Dérivées récursives de Brzozowski pour les regex classiques."""

from itertools import product

import pytest

from automata_extensions.fa import ExtendedNFA
from automata_extensions.regex import derivative


@pytest.mark.parametrize(
    "expression,prefix",
    [
        ("ab", "a"),
        ("(a|b)*abb", "a"),
        ("a*", "a"),
        ("a?b+", "b"),
    ],
)
def test_derivative_recognizes_left_quotient(
    expression: str, prefix: str
) -> None:
    original = ExtendedNFA.from_regex(expression, input_symbols={"a", "b"})
    result = derivative(expression, prefix)
    derived = (
        None
        if result is None
        else ExtendedNFA.from_regex(result, input_symbols={"a", "b"})
    )

    for length in range(4):
        for letters in product("ab", repeat=length):
            suffix = "".join(letters)
            assert (derived is not None and derived.accepts_input(suffix)) == (
                original.accepts_input(prefix + suffix)
            )


def test_empty_language_and_epsilon_derivatives() -> None:
    assert derivative(None, "a") is None
    assert derivative("", "a") is None
    assert derivative("a", "a") == "()"
    assert derivative("a", "b") is None


def test_derivative_supports_escaped_operator_literal() -> None:
    result = derivative(r"\|", "|")

    assert result == "()"


def test_unsupported_syntax_and_invalid_symbol_are_clear_errors() -> None:
    with pytest.raises(ValueError, match="non prise en charge"):
        derivative("a&b", "a")
    with pytest.raises(ValueError, match="parenth"):
        derivative("a(", "a")
    with pytest.raises(ValueError, match="symbole"):
        derivative("a", "ab")
