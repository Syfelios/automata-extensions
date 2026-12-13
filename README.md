# Automata Extensions

Extension pédagogique d’`automata-lib` pour le projet universitaire INF352 (L2 Informatique, Université Grenoble Alpes). Elle propose des algorithmes de théorie des langages et des automates finis, des conversions entre représentations et des outils de visualisation pour expérimenter les constructions étudiées en TD.

## Fonctionnalités

- Analyse de graphes : BFS, DFS, accessibilité, coaccessibilité, émondage, cycles et composantes fortement connexes.
- DFA : complétion, minimisation (dont Brzozowski), relations de langages, produit, quotients, morphismes, classes de Myhill-Nerode et monoïde syntaxique.
- NFA : fermeture epsilon, élimination des transitions epsilon et déterminisation.
- Expressions régulières, dérivées, lemme d’Arden, grammaires régulières et algébriques, reconnaissance Earley et conversion NPDA.
- Exports DOT, SVG, PDF, TikZ et animation HTML de la lecture d’un mot.

Les classes étendent `automata-lib` par composition de mixins sans modifier la bibliothèque d’origine. Certaines opérations délèguent explicitement aux algorithmes existants d’`automata-lib`.

## Installation

Prérequis : Python 3.11 ou supérieur (environnement d’origine : Python 3.13.15), `automata-lib==9.2.0`. Depuis la racine du dépôt :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e .
```

Sur Linux/macOS, activer avec `source .venv/bin/activate`. Pour les exports graphiques et animations, installer [Graphviz](https://graphviz.org/download/) et vérifier `dot -V` dans le terminal. Avec Conda, `conda install -c conda-forge graphviz` est une possibilité. Jupyter et IPython sont nécessaires uniquement pour les notebooks.

## Exemple rapide

```python
from automata_extensions.fa import ExtendedNFA

nfa = ExtendedNFA.from_regex('ab', input_symbols={'a', 'b'})
dfa = nfa.determinize()
print(dfa.accepts_input('ab'))  # True
print(dfa.left_quotient('a').accepts_input('b'))  # True
print(dfa.minimize().is_minimal())  # True
```

## Documentation et tests

- [Guide de référence PDF](docs/Documentation_automata.pdf) : classes et méthodes publiques avec exemples.
- `exemples_api.py` : objets de référence utilisés dans le guide.
- `verifier_exemples.py` : exécution des assertions du guide.
- `demo_complete.ipynb` : présentation de toutes les familles de fonctionnalités et vérifications exécutables.
- `demo_niveau1.ipynb`, `demo_niveau2.ipynb`, `demo_niveau3.ipynb` : démonstrations interactives.

```bash
python -m pytest -q
python verifier_exemples.py
```

La seconde commande nécessite Graphviz pour les exemples graphiques.

## Niveau 2

Les points 42 à 46 (union, intersection, différence, concaténation et étoile)
utilisent les méthodes de `automata-lib` et ont des tests sur les classes
étendues. Les points 47 et 48 ajoutent aux DFA les quotients par un **mot** :

- `dfa.left_quotient("ab")` reconnaît les mots `x` tels que `abx` est accepté ;
- `dfa.right_quotient("ab")` reconnaît les mots `x` tels que `xab` est accepté.

Ces méthodes renvoient de nouveaux `ExtendedDFA` sans changer l'original.
Dans `automata-lib`, les méthodes de même nom sur les **NFA** prennent un autre
NFA et calculent un quotient par un langage : leurs arguments et leur
sémantique sont différents.

Les points 49 à 54 couvrent les expressions rationnelles et les conversions :

- `derivative(regex, symbole)` calcule récursivement une dérivée de
  Brzozowski. Le sous-ensemble pris en charge comprend `|`, la concaténation,
  `*`, `+`, `?` et les parenthèses ; `None` représente le langage vide et `()`
  représente epsilon. Les classes de caractères, le shuffle et
  l'intersection de regex ne sont pas encore analysés par cette fonction.
- `dfa.brzozowski_minimize()` effectue deux renversements et deux
  déterminisations avant de retourner un DFA minimal.
- `ExtendedNFA.from_regex(regex)` et `nfa.determinize()` couvrent les
  conversions regex → NFA → DFA fournies par `automata-lib`.
- `dfa.to_regex()` utilise l'élimination d'états GNFA de `automata-lib` ;
  `dfa.to_regex_arden()` résout les équations des états par le lemme d'Arden.

Dans **VS Code**, ouvrir `demo_niveau2.ipynb`, choisir le noyau Python de l’environnement du projet, puis exécuter les cellules pour voir ces opérations sur
un automate acceptant exactement `ab`.

## Niveau 3

Les points 55 à 62 ajoutent les objets suivants :

- `RegularGrammar.from_dfa(dfa)` et `RegularGrammar.from_nfa(nfa)` convertissent
  un automate en grammaire régulière droite ; `grammar.to_nfa()` et
  `grammar.to_dfa()` réalisent le trajet inverse.
- `grammar.derive("ab")` construit un `DerivationTree` immuable pour le mot,
  ou renvoie `None`. L'arbre peut être décrit par `tree.to_dot()`.
- `solve_arden(A, B)` résout l'équation `X = AX | B`, et
  `RegularEquationSystem(coefficients, constants).solve()` résout un système.
  `dfa.to_regex_arden()` utilise ce même solveur.
- `dfa.myhill_nerode_classes()` représente les classes de mots par un plus
  court mot témoin et le DFA de chaque quotient ; `dfa.residual_automaton()`
  construit le DFA minimal de ces quotients.
- `dfa.is_morphism_to(other, mapping)` vérifie un morphisme fort et
  `dfa.project_states(mapping)` fusionne des états compatibles.
- `dfa.syntactic_monoid()` calcule les transformations induites par les mots
  sur le DFA minimal complet. La taille du monoïde peut être exponentielle.

Les grammaires implémentées sont régulières droites. Les morphismes et le
monoïde sont définis ici pour les DFA ; la conversion de grammaire accepte
aussi les NFA. Le notebook `demo_niveau3.ipynb` montre un exemple complet
avec dessin, dérivation, équations, quotients et monoïde. Dans **VS Code**,
sélectionner le noyau Python de l’environnement du projet et cliquer sur **Run All**.

## Extensions supplémentaires

Les automates DFA et NFA étendus disposent de `shuffle(other)`, qui construit
un `ExtendedNFA` reconnaissant tous les entrelacements d'un mot de chaque
langage. La construction parcourt seulement les couples d'états atteignables
et conserve les transitions epsilon. Le nombre de couples peut atteindre le
produit des nombres d'états des deux automates.

`dfa.animate("abba")` et `nfa.animate("abba")` retournent un fragment HTML avec
les états actifs après chaque préfixe et des boutons de navigation. Dans un
notebook, utiliser `display(HTML(automate.animate("abba")))` après
`from IPython.display import HTML, display`. Le rendu utilise Graphviz `dot`.
`dfa.distinguishing_word(other)` retourne un plus court mot accepté par un
seul des deux DFA, ou `None` si leurs langages sont égaux. Les alphabets
doivent être identiques.

L'objet `RegularLanguage` regroupe les opérations sur les langages réguliers :

```python
from automata_extensions import RegularLanguage

premier = RegularLanguage.from_regex("a", {"a", "b"})
second = RegularLanguage.from_regex("b", {"a", "b"})
assert premier.shuffle(second).enumerate(2) == ("ab", "ba")
assert premier.concatenate(second).accepts("ab")
assert premier.star().accepts("aaa")
cfg_equivalente = premier.to_cfg()
```

`RegularExpression` expose l'AST immuable des expressions classiques, le test
`nullable()`, les dérivées et un DFA construit directement à partir des
résiduels accessibles :

```python
from automata_extensions.regex import RegularExpression

expression = RegularExpression("(a|b)*abb")
dfa = expression.to_dfa({"a", "b"})
assert dfa.accepts_input("aabb")
```

La simplification est locale (éléments neutres, langage vide, union
idempotente) ; elle ne recherche pas une expression minimale. La syntaxe
reste limitée aux opérateurs classiques déjà décrits plus haut. Le DFA des
dérivées peut avoir un nombre exponentiel d'états.

`ContextFreeGrammar` reconnaît des mots par l'algorithme d'Earley et retourne
un `ParseTree` pour une dérivation. Une règle vide représente epsilon :

```python
from automata_extensions.grammar import ContextFreeGrammar

grammaire = ContextFreeGrammar(
    nonterminals={"S"}, terminals={"a", "b"},
    productions={"S": [(), ("a", "S", "b")]}, start="S",
)
assert grammaire.accepts("aabb")
arbre = grammaire.derive("aabb")
assert arbre.word == "aabb"
npda = grammaire.to_npda()
assert npda.accepts_input("aabb")
```

Pour une grammaire fixe, la reconnaissance est cubique en longueur du mot
dans le pire cas. La recherche d'un arbre peut être exponentielle si la
grammaire est ambiguë. Cette API couvre les grammaires algébriques et les
arbres, ainsi que la conversion standard en NPDA. Pour décider l'appartenance
d'un mot, `grammar.accepts(word)` est préférable au simulateur NPDA, qui peut
explorer indéfiniment certaines branches epsilon sur un mot rejeté. Les
grammaires sensibles au contexte et les machines de Turing ne font pas partie
du périmètre implémenté.

## Dessiner un automate dans VS Code

Ouvrir `demo_niveau1.ipynb`, sélectionner le noyau Python de l’environnement du projet, puis
exécuter les cellules. Le notebook crée un `ExtendedDFA` et l'affiche en SVG.
Après une modification de la bibliothèque, redémarrer le noyau avant de
réexécuter le notebook.

Dans une cellule **Code** de Jupyter, l'affichage minimal est :

```python
from IPython.display import SVG, display
from automata_extensions.fa import ExtendedDFA

automate = ExtendedDFA(
    states={"q0", "q1"},
    input_symbols={"a"},
    transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
    initial_state="q0",
    final_states={"q1"},
)
display(SVG(data=automate.to_svg()))
```

`to_dot()` retourne du texte DOT, `to_svg()` du texte SVG, `to_pdf()` des
octets PDF et `to_tikz()` du code LaTeX pour `tikzpicture`. Les trois derniers
utilisent l'exécutable **Graphviz `dot`** ; il doit être disponible dans
`PATH` ou dans l'environnement Conda actif. Aucun module Python de dessin
n'est requis par la bibliothèque. Pour enregistrer les exports :

```python
from pathlib import Path

Path("automate.svg").write_text(automate.to_svg(), encoding="utf-8")
Path("automate.pdf").write_bytes(automate.to_pdf())
Path("automate.tex").write_text(automate.to_tikz(), encoding="utf-8")
```

Le document LaTeX qui inclut `automate.tex` doit charger `\usepackage{tikz}`.

Pour exécuter les tests, dans **Anaconda Prompt** à la racine du projet :

```bat
python -m pytest
```

Le code réutilisable de la
bibliothèque se trouve dans `automata_extensions/` ; les tests automatisés
se trouvent dans `tests/`.

## Licence et attribution

Ce projet s’appuie sur [automata-lib](https://github.com/caleb531/automata), créé par Caleb Evans (copyright 2016–2025), avec ses contributeurs. La licence MIT originale est conservée dans [LICENSE](LICENSE). Les extensions pédagogiques sont distinctes du projet amont. Voir également la [documentation officielle](https://caleb531.github.io/automata/).
