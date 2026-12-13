"""Objets de référence utilisés dans la documentation PDF."""
from automata_extensions import ExtendedDFA, ExtendedNFA, ExtendedGNFA, RegularLanguage
from automata_extensions.grammar import (
    RegularGrammar, Production, DerivationTree, ContextFreeGrammar, ParseTree)
from automata_extensions.regex import RegularExpression, derivative
from automata_extensions.utils import RegularEquationSystem, SyntacticMonoid, solve_arden
from pathlib import Path

# A reconnaît exactement ab ; état x inaccessible.
A = ExtendedDFA(states={'s','t','f','x'}, input_symbols={'a','b'},
    transitions={'s':{'a':'t'}, 't':{'b':'f'}, 'f':{}, 'x':{}},
    initial_state='s', final_states={'f'}, allow_partial=True)
B = ExtendedNFA.from_regex('a', input_symbols={'a','b'}).determinize()
C = ExtendedNFA.from_regex('b', input_symbols={'a','b'}).determinize()
N = ExtendedNFA(states={'s','t','f'}, input_symbols={'a','b'},
    transitions={'s':{'':{'t'}}, 't':{'a':{'f'}}, 'f':{}},
    initial_state='s', final_states={'f'})
G = ExtendedGNFA.from_dfa(A)
L = RegularLanguage.from_regex('a', {'a','b'})
M = RegularLanguage.from_regex('b', {'a','b'})
R = RegularExpression('a|a')
T = RegularExpression('b')
P = Production('a', None)
RG = RegularGrammar({'S'}, {'a'}, {'S':[P]}, 'S')
DT = DerivationTree('S', P)
CFG = ContextFreeGrammar({'S'}, {'a','b'},
    {'S':[(), ('a','S','b')]}, 'S')
PT = ParseTree('a', terminal=True)
E = RegularEquationSystem({'X':{'X':'a'}}, {'X':'b'})
SM = SyntacticMonoid(('q0','q1'), {'a':(1,0)})
