"""Projection compatible et vérification d'un morphisme fort de DFA."""

import pytest

from automata_extensions.fa import ExtendedDFA


def _redundant_dfa() -> ExtendedDFA:
    return ExtendedDFA(
        states={"start", "accept1", "accept2"},
        input_symbols={"a", "b"},
        transitions={
            "start": {"a": "accept1", "b": "accept2"},
            "accept1": {"a": "accept1", "b": "accept2"},
            "accept2": {"a": "accept1", "b": "accept2"},
        },
        initial_state="start",
        final_states={"accept1", "accept2"},
    )


def test_projection_merges_compatible_states_and_preserves_language() -> None:
    original = _redundant_dfa()
    mapping = {"start": "S", "accept1": "F", "accept2": "F"}

    quotient = original.project_states(mapping)

    assert isinstance(quotient, ExtendedDFA)
    assert quotient.states == frozenset({"S", "F"})
    assert quotient.transitions["S"] == {"a": "F", "b": "F"}
    assert quotient.is_equivalent(original)
    assert original.is_morphism_to(quotient, mapping)
    assert len(original.states) == 3


def test_projection_rejects_missing_or_incompatible_fibers() -> None:
    original = _redundant_dfa()

    with pytest.raises(ValueError, match="chaque état"):
        original.project_states({"start": "S"})
    with pytest.raises(ValueError, match="incompatibles"):
        original.project_states(
            {"start": "X", "accept1": "X", "accept2": "X"}
        )
    assert not original.is_morphism_to(original, {"start": "start"})


def test_morphism_rejects_transition_mismatch() -> None:
    original = _redundant_dfa()
    other = ExtendedDFA(
        states={"S", "F"},
        input_symbols={"a", "b"},
        transitions={"S": {"a": "F", "b": "S"}, "F": {"a": "F", "b": "F"}},
        initial_state="S",
        final_states={"F"},
    )

    assert not original.is_morphism_to(
        other, {"start": "S", "accept1": "F", "accept2": "F"}
    )
