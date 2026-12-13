"""Quotients gauche et droit d'un langage de DFA par un mot."""

import pytest

from automata_extensions.fa import ExtendedDFA


def _ends_with_ab() -> ExtendedDFA:
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q1", "b": "q2"},
            "q2": {"a": "q1", "b": "q0"},
        },
        initial_state="q0",
        final_states={"q2"},
    )


def _only_ab() -> ExtendedDFA:
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q1"}, "q1": {"b": "q2"}, "q2": {}},
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )


def test_left_quotient_reads_the_prefix_and_returns_extended_dfa() -> None:
    original = _ends_with_ab()

    quotient = original.left_quotient("a")

    assert isinstance(quotient, ExtendedDFA)
    assert quotient is not original
    assert quotient.initial_state == "q1"
    assert quotient.accepts_input("b")
    assert quotient.accepts_input("ab")
    assert not quotient.accepts_input("")
    assert original.initial_state == "q0"
    assert not original.accepts_input("b")


def test_right_quotient_marks_states_from_which_suffix_is_accepted() -> None:
    original = _ends_with_ab()

    quotient = original.right_quotient("b")

    assert isinstance(quotient, ExtendedDFA)
    assert quotient.final_states == frozenset({"q1"})
    assert quotient.accepts_input("a")
    assert quotient.accepts_input("ba")
    assert not quotient.accepts_input("")
    assert not quotient.accepts_input("ab")
    assert original.final_states == frozenset({"q2"})


def test_quotients_compose_and_empty_word_returns_distinct_copy() -> None:
    original = _only_ab()

    left_identity = original.left_quotient("")
    right_identity = original.right_quotient("")
    composed = original.left_quotient("a").right_quotient("b")

    assert left_identity is not original
    assert right_identity is not original
    assert left_identity.is_equivalent(original)
    assert right_identity.is_equivalent(original)
    assert isinstance(composed, ExtendedDFA)
    assert composed.accepts_input("")
    assert not composed.accepts_input("a")


def test_missing_or_unknown_transition_gives_empty_quotient() -> None:
    original = _only_ab()

    for word in ("bb", "c"):
        assert original.left_quotient(word).is_empty()
        assert original.right_quotient(word).is_empty()
    assert original.accepts_input("ab")


def test_quotient_argument_must_be_a_word() -> None:
    original = _only_ab()

    with pytest.raises(TypeError, match="mot"):
        original.left_quotient(42)
    with pytest.raises(TypeError, match="mot"):
        original.right_quotient(None)
