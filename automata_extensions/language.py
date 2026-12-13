"""Interface immuable pour les langages réguliers."""

from collections.abc import Iterable
from dataclasses import dataclass
from itertools import product

from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA

from .fa import ExtendedDFA, ExtendedNFA


@dataclass(frozen=True)
class RegularLanguage:
    """Un langage régulier représenté par un NFA étendu immuable.

    Les opérations retournent de nouveaux langages. L'automate sous-jacent
    n'est jamais modifié ; ``to_nfa()`` en donne une copie indépendante.
    """

    automaton: ExtendedNFA

    def __post_init__(self) -> None:
        if not isinstance(self.automaton, ExtendedNFA):
            raise TypeError("RegularLanguage exige un ExtendedNFA")

    @classmethod
    def from_regex(
        cls, expression: str | None, alphabet: Iterable[str]
    ) -> "RegularLanguage":
        """Construit le langage d'une regex ; ``None`` désigne l'ensemble vide."""
        symbols = frozenset(alphabet)
        if expression is None:
            nfa = ExtendedNFA(
                states={0}, input_symbols=symbols, transitions={0: {}},
                initial_state=0, final_states=set(),
            )
        else:
            nfa = ExtendedNFA.from_regex(expression, input_symbols=symbols)
        return cls(nfa)

    @classmethod
    def from_automaton(cls, automaton: DFA | NFA | GNFA) -> "RegularLanguage":
        """Copie le langage d'un DFA, NFA ou GNFA sans modifier l'argument."""
        if isinstance(automaton, DFA):
            return cls(ExtendedNFA.from_dfa(automaton))
        if isinstance(automaton, NFA):
            return cls(ExtendedNFA(
                states=automaton.states,
                input_symbols=automaton.input_symbols,
                transitions=automaton.transitions,
                initial_state=automaton.initial_state,
                final_states=automaton.final_states,
            ))
        if isinstance(automaton, GNFA):
            return cls.from_regex(automaton.to_regex(), automaton.input_symbols)
        raise TypeError("Un DFA, NFA ou GNFA est requis")

    @property
    def alphabet(self) -> frozenset[str]:
        """Alphabet de la représentation courante."""
        return frozenset(self.automaton.input_symbols)

    def accepts(self, word: str) -> bool:
        """Teste si ``word`` appartient au langage."""
        return self.automaton.accepts_input(word)

    def __contains__(self, word: str) -> bool:
        return self.accepts(word)

    def to_nfa(self) -> ExtendedNFA:
        """Retourne une copie de l'automate représentant le langage."""
        return self.automaton.copy()

    def to_dfa(self) -> ExtendedDFA:
        """Déterminise la représentation NFA."""
        return self.automaton.determinize()

    def to_regex(self) -> str | None:
        """Calcule une expression régulière par élimination d'états."""
        return self.automaton.to_regex()

    def to_grammar(self):
        """Retourne une grammaire régulière droite équivalente."""
        from .grammar import RegularGrammar

        return RegularGrammar.from_nfa(self.automaton)

    def to_cfg(self):
        """Retourne une grammaire algébrique équivalente au NFA courant."""
        from .grammar import ContextFreeGrammar

        names = {state: ("state", state) for state in self.automaton.states}
        productions = {names[state]: [] for state in self.automaton.states}
        for state, outgoing in self.automaton.transitions.items():
            for symbol, destinations in outgoing.items():
                for destination in destinations:
                    rhs = (symbol, names[destination]) if symbol else (names[destination],)
                    productions[names[state]].append(rhs)
        for state in self.automaton.final_states:
            productions[names[state]].append(())
        return ContextFreeGrammar(
            nonterminals=names.values(),
            terminals=self.automaton.input_symbols,
            productions=productions,
            start=names[self.automaton.initial_state],
        )

    def enumerate(self, max_length: int) -> tuple[str, ...]:
        """Énumère les mots acceptés de longueur au plus ``max_length``.

        La complexité est exponentielle en ``max_length`` ; une borne est
        donc obligatoire, même pour un langage infini.
        """
        if not isinstance(max_length, int) or max_length < 0:
            raise ValueError("max_length doit être un entier positif ou nul")
        alphabet = sorted(self.alphabet)
        return tuple(
            "".join(letters)
            for length in range(max_length + 1)
            for letters in product(alphabet, repeat=length)
            if self.accepts("".join(letters))
        )

    def union(self, other: "RegularLanguage") -> "RegularLanguage":
        """Retourne l'union de deux langages réguliers."""
        self._require_language(other)
        return type(self)(self.automaton.union(other.automaton))

    def concatenate(self, other: "RegularLanguage") -> "RegularLanguage":
        """Retourne la concaténation des deux langages."""
        self._require_language(other)
        return type(self)(self.automaton.concatenate(other.automaton))

    def star(self) -> "RegularLanguage":
        """Retourne la fermeture de Kleene du langage."""
        return type(self)(self.automaton.kleene_star())

    def reverse(self) -> "RegularLanguage":
        """Retourne le langage miroir."""
        return type(self)(self.automaton.reverse())

    def shuffle(self, other: "RegularLanguage") -> "RegularLanguage":
        """Retourne tous les entrelacements des deux langages."""
        self._require_language(other)
        return type(self)(self.automaton.shuffle(other.automaton))

    @staticmethod
    def _require_language(other: "RegularLanguage") -> None:
        if not isinstance(other, RegularLanguage):
            raise TypeError("Un RegularLanguage est requis")
