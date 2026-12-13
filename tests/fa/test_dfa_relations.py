"""Minimisation et relations de langage entre DFA."""

from automata_extensions.fa import ExtendedDFA


def _ends_in_a() -> ExtendedDFA:
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q1", "b": "q0"},
        },
        initial_state="q0",
        final_states={"q1"},
    )


def _contains_a() -> ExtendedDFA:
    return ExtendedDFA(
        states={"s0", "s1"},
        input_symbols={"a", "b"},
        transitions={
            "s0": {"a": "s1", "b": "s0"},
            "s1": {"a": "s1", "b": "s1"},
        },
        initial_state="s0",
        final_states={"s1"},
    )


def test_minimize_removes_unreachable_state_and_returns_extended_dfa() -> None:
    dfa = _ends_in_a()
    redundant = ExtendedDFA(
        states=dfa.states | {"unreachable"},
        input_symbols=dfa.input_symbols,
        transitions={**dfa.transitions, "unreachable": {"a": "unreachable", "b": "unreachable"}},
        initial_state=dfa.initial_state,
        final_states=dfa.final_states,
    )

    minimized = redundant.minimize()

    assert not redundant.is_minimal()
    assert isinstance(minimized, ExtendedDFA)
    assert len(minimized.states) == 2
    assert minimized.is_minimal()
    assert redundant.is_equivalent(minimized)
    assert len(redundant.states) == 3


def test_inclusion_equivalence_and_disjointness() -> None:
    ends_in_a = _ends_in_a()
    contains_a = _contains_a()
    renamed = ExtendedDFA(
        states={"A", "B"},
        input_symbols={"a", "b"},
        transitions={"A": {"a": "B", "b": "A"}, "B": {"a": "B", "b": "A"}},
        initial_state="A",
        final_states={"B"},
    )
    only_b = ExtendedDFA(
        states={"start", "accepted"},
        input_symbols={"a", "b"},
        transitions={"start": {"b": "accepted"}, "accepted": {"b": "accepted"}},
        initial_state="start",
        final_states={"accepted"},
        allow_partial=True,
    )

    assert ends_in_a.is_included_in(contains_a)
    assert not contains_a.is_included_in(ends_in_a)
    assert ends_in_a.is_equivalent(renamed)
    assert not ends_in_a.is_equivalent(contains_a)
    assert ends_in_a.is_disjoint(only_b)


def test_inherited_boolean_operations_preserve_extended_type() -> None:
    ends_in_a = _ends_in_a()
    contains_a = _contains_a()

    union = ends_in_a.union(contains_a)
    intersection = ends_in_a.intersection(contains_a)
    difference = contains_a.difference(ends_in_a)

    assert all(isinstance(result, ExtendedDFA) for result in (union, intersection, difference))
    assert union.accepts_input("ab")
    assert intersection.accepts_input("a")
    assert not intersection.accepts_input("ab")
    assert difference.accepts_input("ab")
    assert not difference.accepts_input("a")
