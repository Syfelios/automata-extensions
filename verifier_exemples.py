from exemples_api import *

# Automates finis : construction et parcours
assert A.accepts_input('ab')
assert N.accepts_input('a')
assert isinstance(G, ExtendedGNFA)
from automata_extensions import ExtendedFA; assert isinstance(A, ExtendedFA)
assert set(A.bfs()) == {'s','t','f'}
assert set(A.dfs()) == {'s','t','f'}
assert set(A.dfs_recursive()) == {'s','t','f'}
assert A.reachable_states('t') == {'t','f'}
assert A.predecessor_states('f') == {'t'}
assert A.accessible_states() == {'s','t','f'}
assert not A.is_accessible('x')
assert A.coaccessible_states() == {'s','t','f'}
assert A.is_coaccessible('t')
assert A.useful_states() == {'s','t','f'}
assert A.subautomaton({'s','t'}).is_empty()
assert not A.is_trim()
assert A.trim().is_trim()
assert not A.has_cycle()
assert not A.has_cycle_from('s')
assert len(A.strongly_connected_components()) == 4
assert not A.is_strongly_connected()
assert A.is_deterministic() and not N.is_deterministic()
assert not A.is_empty()
assert A.is_finite()

# Automates finis : conversions et visualisation
assert ExtendedNFA.from_regex(A.to_regex()).accepts_input('ab')
assert B.shuffle(C).accepts_input('ba')
assert 'digraph' in A.to_dot()
assert '<svg' in A.to_svg()
assert A.to_pdf().startswith(b'%PDF')
assert 'tikzpicture' in A.to_tikz()
assert 'svg' in A.animate('ab')

# DFA : complétude, relations et opérations
assert not A.is_complete()
assert A.complete('puits').is_complete()
assert A.minimize().is_equivalent(A)
assert A.minimize().is_minimal()
assert A.is_included_in(A)
assert A.is_equivalent(A.trim())
assert A.distinguishing_word(B) == 'a'
assert A.is_disjoint(B)
assert not A.is_universal()
assert A.is_isomorphic(A)
assert A.product(A).accepts_input('ab')
assert not A.is_prefix_closed()
assert A.prefix_closure().accepts_input('a')
assert A.largest_prefix_closed_sublanguage().is_empty()
assert A.left_quotient('a').accepts_input('b')
assert A.right_quotient('b').accepts_input('a')
assert A.to_nfa().accepts_input('ab')
assert A.reverse().accepts_input('ba')
assert A.brzozowski_minimize().is_equivalent(A)
assert ExtendedNFA.from_regex(A.to_regex_arden()).accepts_input('ab')

# DFA : équivalence des états et structures algébriques
assert frozenset({'s','f'}) in A.distinguishable_state_pairs()
assert frozenset({'x'}) in A.equivalent_state_classes()
assert A.myhill_nerode_classes()['a'].accepts_input('b')
assert '' in A.language_quotients()
assert A.residual_automaton().is_equivalent(A)
assert A.is_morphism_to(A, {q:q for q in A.states})
assert A.project_states({q:q for q in A.states}).is_equivalent(A)
assert len(A.syntactic_monoid()) > 0

# NFA : epsilon et déterminisation
assert N.epsilon_closure('s') == {'s','t'}
assert N.eliminate_epsilon().accepts_input('a')
assert N.determinize().accepts_input('a')
assert N.to_dfa().accepts_input('a')

# Langages réguliers
assert RegularLanguage(N).accepts('a')
assert RegularLanguage.from_regex('a', {'a'}).accepts('a')
assert RegularLanguage.from_automaton(A).accepts('ab')
assert L.alphabet == {'a','b'}
assert L.accepts('a') and not L.accepts('b')
assert L.to_nfa().accepts_input('a')
assert L.to_dfa().accepts_input('a')
assert ExtendedNFA.from_regex(L.to_regex()).accepts_input('a')
assert L.to_grammar().derive('a').word == 'a'
assert L.to_cfg().accepts('a')
assert L.enumerate(2) == ('a',)
assert L.union(M).accepts('b')
assert L.concatenate(M).accepts('ab')
assert L.star().accepts('aaa')
assert L.concatenate(M).reverse().accepts('ba')
assert L.shuffle(M).enumerate(2) == ('ab','ba')

# Expressions régulières
assert RegularExpression('a').to_regex() == 'a'
assert derivative('ab','a') == 'b'
assert R.to_regex() == 'a'
assert not R.nullable()
assert R.derivative('a').nullable()
assert R.simplify().to_regex() == 'a'
assert R.union(T).to_dfa({'a','b'}).accepts_input('b')
assert R.concatenate(T).to_dfa({'a','b'}).accepts_input('ab')
assert R.star().nullable()
assert R.to_nfa({'a','b'}).accepts_input('a')
assert R.to_dfa({'a','b'}).accepts_input('a')

# Grammaires régulières et arbres
assert Production('a', None).terminal == 'a'
assert RG.derive('a').word == 'a'
assert RegularGrammar.from_dfa(A).derive('ab').word == 'ab'
assert RegularGrammar.from_nfa(N).derive('a').word == 'a'
assert RG.to_nfa().accepts_input('a')
assert RG.to_dfa().accepts_input('a')
assert RG.derive('b') is None
assert DT.production == P
assert DT.word == 'a'
assert 'digraph' in DT.to_dot()

# Grammaires algébriques et automates à pile
assert CFG.accepts('')
assert CFG.accepts('aabb') and not CFG.accepts('abb')
assert CFG.derive('aabb').word == 'aabb'
assert CFG.to_npda().accepts_input('aabb')
assert ParseTree('a', terminal=True).word == 'a'
assert PT.word == 'a'
assert 'digraph' in PT.to_dot()

# Équations rationnelles et monoïde syntaxique
assert solve_arden('a','b') == 'a*b'
assert E.solve()['X'] == 'a*b'
assert A.initial_state in RegularEquationSystem.from_dfa(A).solve()
assert E.solve() == {'X':'a*b'}
assert len(SM) == 2
assert len(SyntacticMonoid.from_dfa(A)) > 0
assert SM.multiply((1,0),(1,0)) == SM.identity
assert SM.transformation('aa') == SM.identity
assert len(SM) == len(SM.elements)

print("Tous les exemples de la documentation sont validés.")
