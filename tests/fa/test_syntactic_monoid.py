"""Monoïde syntaxique de langages réguliers simples."""

import pytest

from automata_extensions.fa import ExtendedDFA
from automata_extensions.utils import SyntacticMonoid


def test_even_number_of_a_has_two_element_group() -> None:
    even = ExtendedDFA(
        states={"even", "odd"},
        input_symbols={"a"},
        transitions={"even": {"a": "odd"}, "odd": {"a": "even"}},
        initial_state="even",
        final_states={"even"},
    )

    monoid = even.syntactic_monoid()
    swap = monoid.transformation("a")

    assert isinstance(monoid, SyntacticMonoid)
    assert len(monoid) == 2
    assert monoid.multiply(swap, swap) == monoid.identity
    assert monoid.transformation("aa") == monoid.identity
    assert monoid.representatives[monoid.identity] == ""
    assert even.states == frozenset({"even", "odd"})


def test_contains_a_has_idempotent_letter() -> None:
    contains = ExtendedDFA(
        states={"before", "after"},
        input_symbols={"a", "b"},
        transitions={
            "before": {"a": "after", "b": "before"},
            "after": {"a": "after", "b": "after"},
        },
        initial_state="before",
        final_states={"after"},
    )

    monoid = contains.syntactic_monoid()
    a = monoid.transformation("a")

    assert len(monoid) == 2
    assert monoid.transformation("b") == monoid.identity
    assert monoid.multiply(a, a) == a
    assert monoid.transformation("ba") == a
    with pytest.raises(ValueError, match="Symbole inconnu"):
        monoid.transformation("c")


def test_partial_dfa_is_completed_before_monoid_construction() -> None:
    only_a = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    monoid = only_a.syntactic_monoid()

    assert len(monoid) == 3
    assert len(monoid.states) == 3
    assert monoid.transformation("aaa") == monoid.transformation("aa")
    assert only_a.states == frozenset({"q0", "q1"})


def test_monoid_rejects_invalid_generator() -> None:
    with pytest.raises(ValueError, match="invalide"):
        SyntacticMonoid(("q0", "q1"), {"a": (0, 2)})
