"""Couche de comportements communs aux automates finis étendus."""

from .fa_mixins.accessibility import AccessibilityMixin
from .fa_mixins.animation import AnimationMixin
from .fa_mixins.coaccessibility import CoaccessibilityMixin
from .fa_mixins.cycle import CycleMixin
from .fa_mixins.determinism import DeterminismMixin
from .fa_mixins.language import LanguageMixin
from .fa_mixins.regex_conversion import RegexConversionMixin
from .fa_mixins.shuffle import ShuffleMixin
from .fa_mixins.strongly_connected_components import (
    StronglyConnectedComponentsMixin,
)
from .fa_mixins.subautomaton import SubautomatonMixin
from .fa_mixins.trim import TrimMixin
from .fa_mixins.traversal import TraversalMixin
from .fa_mixins.visualization import VisualizationMixin


class ExtendedFA(
    TraversalMixin,
    AccessibilityMixin,
    CoaccessibilityMixin,
    SubautomatonMixin,
    TrimMixin,
    CycleMixin,
    DeterminismMixin,
    StronglyConnectedComponentsMixin,
    LanguageMixin,
    RegexConversionMixin,
    ShuffleMixin,
    AnimationMixin,
    VisualizationMixin,
):
    """Couche partagée sans état ni constructeur propre.

    Cette classe est placée avant DFA, NFA ou GNFA dans la MRO. Elle ne
    sous-classe pas ``automata.fa.fa.FA`` : cela créerait un conflit C3 avec
    les classes concrètes qui héritent déjà de FA dans automata-lib 9.2.0.
    Les comportements communs sont composés ici par des mixins.
    """
