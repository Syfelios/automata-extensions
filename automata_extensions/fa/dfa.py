"""DFA étendu, compatible avec automata-lib 9.2.0."""

from automata.fa.dfa import DFA

from .dfa_mixins.completeness import CompletenessMixin
from .dfa_mixins.arden import ArdenMixin
from .dfa_mixins.brzozowski import BrzozowskiMixin
from .dfa_mixins.conversions import DFAConversionsMixin
from .dfa_mixins.isomorphism import IsomorphismMixin
from .dfa_mixins.prefix import PrefixMixin
from .dfa_mixins.product import ProductMixin
from .dfa_mixins.relations import DFARelationsMixin
from .dfa_mixins.state_equivalence import StateEquivalenceMixin
from .dfa_mixins.quotients import WordQuotientMixin
from .dfa_mixins.residuals import ResidualMixin
from .dfa_mixins.morphisms import DFAMorphismMixin
from .dfa_mixins.syntactic_monoid import SyntacticMonoidMixin
from .fa import ExtendedFA


class ExtendedDFA(
    CompletenessMixin,
    ArdenMixin,
    BrzozowskiMixin,
    DFARelationsMixin,
    DFAConversionsMixin,
    IsomorphismMixin,
    StateEquivalenceMixin,
    WordQuotientMixin,
    ResidualMixin,
    DFAMorphismMixin,
    SyntacticMonoidMixin,
    PrefixMixin,
    ProductMixin,
    ExtendedFA,
    DFA,
):
    """DFA doté des fonctionnalités communes et des relations de langage."""
