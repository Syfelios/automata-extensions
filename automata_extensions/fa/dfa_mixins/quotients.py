"""Quotients gauche et droit du langage d'un DFA par un mot."""

from collections.abc import Hashable
from typing import Self


_MISSING = object()


class WordQuotientMixin:
    """Construit les deux quotients d'un DFA sans modifier ses transitions."""

    def _after_word(self, state: Hashable, word: str) -> Hashable | object:
        """Suit le chemin depuis ``state``, ou signale une transition absente."""
        for symbol in word:
            state = self.transitions[state].get(symbol, _MISSING)
            if state is _MISSING:
                return _MISSING
        return state

    def left_quotient(self, word: str) -> Self:
        """Retourne le DFA du langage ``word⁻¹ L``.

        Un suffixe ``x`` est accepté exactement quand ``word + x`` est
        accepté par l'automate d'origine. On lit donc ``word`` depuis l'état
        initial, puis on prend l'état atteint comme nouvel état initial.

        Parameters
        ----------
        word
            Mot préfixe sur l'alphabet de l'automate.

        Returns
        -------
        Self
            Nouveau DFA étendu ; son langage est vide si le chemin échoue.

        Raises
        ------
        TypeError
            Si ``word`` n'est pas une chaîne de caractères.

        Complexity
        ----------
        O(|word| + |Q| + |E|) en temps et en espace, reconstruction comprise.

        Notes
        -----
        ``NFA.left_quotient()`` de automata-lib prend un autre NFA et calcule
        un quotient par un langage. Cette méthode DFA calcule le quotient
        par un seul mot, conformément au point 47 du sujet.
        """
        if not isinstance(word, str):
            raise TypeError("Le quotient gauche exige un mot (str)")

        reached = self._after_word(self.initial_state, word)
        parameters = dict(self.input_parameters)
        if reached is _MISSING:
            parameters["final_states"] = frozenset()
        else:
            parameters["initial_state"] = reached
        return self.__class__(**parameters)

    def right_quotient(self, word: str) -> Self:
        """Retourne le DFA du langage ``L / word``.

        Un préfixe ``x`` est accepté exactement quand ``x + word`` est
        accepté par l'automate d'origine. Un état est donc final dans le
        résultat si la lecture de ``word`` depuis cet état mène à un état
        final d'origine. Cette opération est la duale du quotient gauche.

        Parameters
        ----------
        word
            Mot suffixe sur l'alphabet de l'automate.

        Returns
        -------
        Self
            Nouveau DFA étendu, avec les mêmes états et transitions.

        Raises
        ------
        TypeError
            Si ``word`` n'est pas une chaîne de caractères.

        Complexity
        ----------
        O(|Q| × |word| + |E|) en temps et O(|Q| + |E|) en espace.

        Notes
        -----
        ``NFA.right_quotient()`` de automata-lib prend un autre NFA, et non
        un mot. Cette méthode DFA garde la sémantique du point 48 du sujet.
        """
        if not isinstance(word, str):
            raise TypeError("Le quotient droit exige un mot (str)")

        final_states = {
            state
            for state in self.states
            if (reached := self._after_word(state, word)) is not _MISSING
            and reached in self.final_states
        }
        parameters = dict(self.input_parameters)
        parameters["final_states"] = final_states
        return self.__class__(**parameters)
