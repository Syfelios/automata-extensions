"""Parcours en largeur et en profondeur des automates finis."""

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA


def test_dfa_bfs_and_dfs_visit_each_reachable_state_once() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q3", "b": "q1"},
            "q2": {"a": "q3", "b": "q2"},
            "q3": {"a": "q3", "b": "q3"},
            "q4": {"a": "q4", "b": "q4"},
        },
        initial_state="q0",
        final_states={"q3"},
    )

    assert dfa.bfs() == ("q0", "q1", "q2", "q3")
    assert dfa.dfs() == ("q0", "q1", "q3", "q2")
    assert dfa.dfs_recursive() == ("q0", "q1", "q3", "q2")
    assert dfa.accessible_states() == frozenset({"q0", "q1", "q2", "q3"})


def test_nfa_traversals_follow_epsilon_and_ignore_unreachable_state() -> None:
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {"a": {"q1"}},
            "q3": {"a": {"q3"}},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    for order in (nfa.bfs(), nfa.dfs()):
        assert order[0] == "q0"
        assert len(order) == 3
        assert set(order) == {"q0", "q1", "q2"}
    assert set(nfa.dfs_recursive()) == {"q0", "q1", "q2"}


def test_single_state_traversal_and_gnfa_traversal() -> None:
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states={"q0"},
    )

    assert dfa.bfs() == ("q0",)
    assert dfa.dfs() == ("q0",)

    gnfa = ExtendedGNFA.from_dfa(dfa)
    assert set(gnfa.bfs()) == gnfa.accessible_states()
    assert set(gnfa.dfs()) == gnfa.accessible_states()
    assert "q1" not in gnfa.bfs()
