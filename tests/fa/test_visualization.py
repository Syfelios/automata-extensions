"""Description DOT et exports graphiques des automates finis."""

import shutil

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA


def _dfa() -> ExtendedDFA:
    return ExtendedDFA(
        states={'q"0', "q_1"},
        input_symbols={"a"},
        transitions={'q"0': {"a": "q_1"}, "q_1": {"a": "q_1"}},
        initial_state='q"0',
        final_states={"q_1"},
    )


def test_dfa_dot_has_initial_arrow_final_state_and_escaped_labels() -> None:
    dfa = _dfa()

    dot = dfa.to_dot()

    assert dot.startswith("digraph Automate {")
    assert 'n0 [label="q\\"0", shape=circle];' in dot
    assert 'n1 [label="q_1", shape=doublecircle];' in dot
    assert "__start__ -> n0;" in dot
    assert 'n0 -> n1 [label="a"];' in dot
    assert dfa.states == frozenset({'q"0', "q_1"})


def test_nfa_dot_shows_epsilon_and_gnfa_omits_absent_edges() -> None:
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {"a": {"q1"}}},
        initial_state="q0",
        final_states={"q1"},
    )
    gnfa = ExtendedGNFA.from_dfa(_dfa())

    assert '[label="ε"]' in nfa.to_dot()
    assert "doublecircle" in nfa.to_dot()
    assert "digraph Automate" in gnfa.to_dot()
    assert '[label="None"]' not in gnfa.to_dot()


@pytest.mark.skipif(shutil.which("dot") is None, reason="Graphviz absent")
def test_svg_pdf_and_tikz_exports_with_real_graphviz() -> None:
    dfa = _dfa()
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
    )

    svg = dfa.to_svg()
    pdf = dfa.to_pdf()
    tikz = dfa.to_tikz()

    assert "<svg" in svg
    assert "q_1" in svg
    assert pdf.startswith(b"%PDF-")
    assert "<svg" in ExtendedGNFA.from_dfa(dfa).to_svg()
    assert tikz.startswith(r"\begin{tikzpicture}")
    assert r"q\_1" in tikz
    assert r"\draw[->]" in tikz
    assert r"\(\varepsilon\)" in nfa.to_tikz()
    assert tikz.rstrip().endswith(r"\end{tikzpicture}")


def test_missing_graphviz_reports_installation_hint(monkeypatch: pytest.MonkeyPatch) -> None:
    from automata_extensions.fa.fa_mixins import visualization

    monkeypatch.setattr(visualization.shutil, "which", lambda _: None)
    monkeypatch.setattr(visualization.sys, "prefix", "Z:/missing-conda")

    with pytest.raises(RuntimeError, match="Graphviz introuvable"):
        _dfa().to_svg()
