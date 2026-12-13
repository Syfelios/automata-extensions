"""Produit cartésien des DFA et universalité du langage."""

import pytest

from automata_extensions.fa import ExtendedDFA


def _ends_in_a() -> ExtendedDFA:
    return ExtendedDFA(
        states={"s0", "s1"},
        input_symbols={"a", "b"},
        transitions={
            "s0": {"a": "s1", "b": "s0"},
            "s1": {"a": "s1", "b": "s0"},
        },
        initial_state="s0",
        final_states={"s1"},
    )


def test_product_keeps_state_pairs_and_recognizes_intersection() -> None:
    left = _ends_in_a()
    right = ExtendedDFA(
        states={"t0", "t1"},
        input_symbols={"a", "b"},
        transitions={
            "t0": {"a": "t0", "b": "t1"},
            "t1": {"a": "t1", "b": "t0"},
        },
        initial_state="t0",
        final_states={"t1"},
    )

    product = left.product(right)

    assert isinstance(product, ExtendedDFA)
    assert len(product.states) == 4
    assert product.initial_state == ("s0", "t0")
    assert product.transitions[("s0", "t0")]["b"] == ("s0", "t1")
    assert product.final_states == frozenset({("s1", "t1")})
    assert product.accepts_input("ba")
    assert not product.accepts_input("a")
    assert not product.accepts_input("bb")
    assert left.states == frozenset({"s0", "s1"})
    assert right.states == frozenset({"t0", "t1"})


def test_product_preserves_partial_transitions_and_omits_unreachable_pairs() -> None:
    left = ExtendedDFA(
        states={"start", "unused"},
        input_symbols={"a"},
        transitions={"start": {"a": "start"}, "unused": {"a": "unused"}},
        initial_state="start",
        final_states={"start"},
    )
    right = ExtendedDFA(
        states={"r"},
        input_symbols={"a"},
        transitions={"r": {}},
        initial_state="r",
        final_states={"r"},
        allow_partial=True,
    )

    product = left.product(right)

    assert product.states == frozenset({("start", "r")})
    assert product.transitions[("start", "r")] == {}
    assert product.accepts_input("")
    assert not product.accepts_input("a")


def test_product_requires_matching_alphabets() -> None:
    left = _ends_in_a()
    right = ExtendedDFA(
        states={"r"},
        input_symbols={"a"},
        transitions={"r": {"a": "r"}},
        initial_state="r",
        final_states={"r"},
    )

    with pytest.raises(ValueError, match="alphabet"):
        left.product(right)
    with pytest.raises(TypeError, match="DFA"):
        left.product(object())


def test_universality_including_partial_and_empty_alphabet() -> None:
    partial = ExtendedDFA(
        states={"q"},
        input_symbols={"a"},
        transitions={"q": {}},
        initial_state="q",
        final_states={"q"},
        allow_partial=True,
    )
    universal = ExtendedDFA(
        states={"q"},
        input_symbols={"a"},
        transitions={"q": {"a": "q"}},
        initial_state="q",
        final_states={"q"},
    )
    empty_alphabet = ExtendedDFA(
        states={"q"},
        input_symbols=set(),
        transitions={"q": {}},
        initial_state="q",
        final_states={"q"},
    )

    assert not partial.is_universal()
    assert universal.is_universal()
    assert empty_alphabet.is_universal()
    assert partial.transitions["q"] == {}
