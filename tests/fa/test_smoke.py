"""Vérifications de compatibilité avec automata-lib 9.2.0."""

from automata.fa.dfa import DFA
from automata.fa.fa import FA
from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedDFA, ExtendedFA, ExtendedGNFA, ExtendedNFA


def test_public_imports() -> None:
    """Les quatre classes structurantes sont accessibles depuis fa."""
    assert ExtendedFA is not None
    assert ExtendedDFA is not None
    assert ExtendedNFA is not None
    assert ExtendedGNFA is not None


def test_extended_dfa_construction_and_copy() -> None:
    """Le constructeur, l'API et copy() de DFA restent fonctionnels."""
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states={"q1"},
    )

    assert isinstance(dfa, (ExtendedFA, DFA, FA))
    assert dfa.accepts_input("a")
    assert not dfa.accepts_input("")
    assert isinstance(dfa.copy(), ExtendedDFA)


def test_extended_nfa_construction_and_copy() -> None:
    """Le constructeur, l'API et copy() de NFA restent fonctionnels."""
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": {"q1"}}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
    )

    assert isinstance(nfa, (ExtendedFA, NFA, FA))
    assert nfa.accepts_input("a")
    assert not nfa.accepts_input("")
    assert isinstance(nfa.copy(), ExtendedNFA)


def test_extended_gnfa_from_dfa_and_copy() -> None:
    """La conversion et copy() préservent le type ExtendedGNFA."""
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states={"q1"},
    )

    gnfa = ExtendedGNFA.from_dfa(dfa)
    assert isinstance(gnfa, ExtendedGNFA)
    assert isinstance(gnfa.copy(), ExtendedGNFA)
