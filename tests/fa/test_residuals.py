"""Classes de mots et automate des langages résiduels."""

from automata_extensions.fa import ExtendedDFA


def test_partial_dfa_has_implicit_empty_residual() -> None:
    only_a = ExtendedDFA(
        states={"start", "accept", "unused"},
        input_symbols={"a"},
        transitions={
            "start": {"a": "accept"},
            "accept": {},
            "unused": {"a": "unused"},
        },
        initial_state="start",
        final_states={"accept"},
        allow_partial=True,
    )

    classes = only_a.myhill_nerode_classes()
    residual = only_a.residual_automaton()

    assert set(classes) == {"", "a", "aa"}
    assert all(isinstance(automaton, ExtendedDFA) for automaton in classes.values())
    assert classes[""].accepts_input("a")
    assert classes["a"].accepts_input("")
    assert classes["aa"].is_empty()
    assert isinstance(residual, ExtendedDFA)
    assert residual.states == frozenset({"", "a", "aa"})
    assert residual.transitions[""]["a"] == "a"
    assert residual.transitions["a"]["a"] == "aa"
    assert residual.transitions["aa"]["a"] == "aa"
    assert residual.is_minimal()
    assert residual.is_equivalent(only_a)
    assert only_a.states == frozenset({"start", "accept", "unused"})


def test_all_words_have_single_myhill_nerode_class() -> None:
    universal = ExtendedDFA(
        states={"q"},
        input_symbols={"a"},
        transitions={"q": {"a": "q"}},
        initial_state="q",
        final_states={"q"},
    )

    assert set(universal.language_quotients()) == {""}
    assert universal.residual_automaton().is_universal()
