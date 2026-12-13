"""Entrelacement des mots de deux automates."""

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


def test_shuffle_interleaves_two_fixed_words() -> None:
    left = ExtendedDFA(
        states={0, 1, 2},
        input_symbols={"a", "b"},
        transitions={0: {"a": 1}, 1: {"b": 2}, 2: {}},
        initial_state=0,
        final_states={2},
        allow_partial=True,
    )
    right = ExtendedNFA.from_regex("c", input_symbols={"c"})
    result = left.shuffle(right)

    assert isinstance(result, ExtendedNFA)
    assert result.input_symbols == {"a", "b", "c"}
    assert {word for word in ("abc", "acb", "cab", "bac", "ab", "ccab")
            if result.accepts_input(word)} == {"abc", "acb", "cab"}
    assert left.accepts_input("ab")
    assert right.accepts_input("c")


def test_shuffle_preserves_epsilon_choices() -> None:
    left = ExtendedNFA.from_regex("a", input_symbols={"a"})
    right = ExtendedNFA(
        states={"s", "t"},
        input_symbols={"b"},
        transitions={"s": {"": {"t"}}, "t": {"b": {"t"}}},
        initial_state="s",
        final_states={"t"},
    )
    result = left.shuffle(right)

    assert all(result.accepts_input(word) for word in ("a", "ba", "abb", "bbab"))
    assert all(not result.accepts_input(word) for word in ("", "bb", "aa"))
    assert "" in right.transitions["s"]
