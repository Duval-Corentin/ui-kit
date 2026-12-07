# Journal des versions

## Non publié
- Publication automatique : après le merge sur `main` et une CI réussie, `release.yml` crée le tag `vX.Y.Z` et la release GitHub (section du CHANGELOG) si la version de `pyproject.toml` n'a pas encore de tag. La CI des PR vérifie la version et le CHANGELOG (job « Version »).

## v1.3.0
**Texte plus grand sur les grands écrans** (version mineure : rien à changer dans les applis).

- La taille de la racine, donc de toute la charte (texte, espacements, contrôles, en `rem`), suit la largeur de la fenêtre : 100 % jusqu'à 1 600 px, puis elle grandit régulièrement (≈ 107 % à 1 920 px, 121 % à 2 560 px) jusqu'à 150 % à 3 840 px et plus. Rien ne change sur téléphone, tablette ni portable.
- La taille choisie dans les Réglages s'y multiplie : `<html data-text-size>` pose désormais `--ui-text-scale` (1,125 ou 1,25) au lieu d'une taille fixe, et « Grande » agrandit aussi sur grand écran.
- Une taille en `px` dans une appli (canvas, SVG, cartes) ne suit pas.

## v1.2.0
**Utilisateur connecté** à droite de l'en-tête, avec un lien pour se déconnecter (version mineure : rien ne change pour une appli qui ne s'en sert pas).

- `setup(current_user=…, logout_url=…)` : `current_user(request)` donne l'utilisateur connecté (objet avec `username` et `display_name`, comme `auth.User` des applis) ou None ; `logout_url` est l'adresse de déconnexion de la gestion des accès.
- Nouveau bloc `user` de `ui/base.html`, tout à droite (après le menu Réglages), et macro `user_menu(txt, user, logout_url)` : icône et nom affiché (le pseudo s'il n'y en a pas) ; le menu redit le nom et le pseudo, puis « Se déconnecter ». Sur téléphone (≤ 40rem), l'icône seule.
- Rien n'est montré à un visiteur anonyme, ni sans `current_user` (appli publique) : une page publique d'une appli en partie réservée ne reçoit pas l'utilisateur et n'affiche donc rien.
- Textes en français et en anglais (`signed_in_as`, `logout`) ; la page `/_charte` montre un exemple quand personne n'est connecté.

## v1.1.1
- Correctif : le bouton « Menu » de la navigation (`.ui-nav-toggle`) s'affichait aussi sur grand écran, à côté des liens : `.ui-btn` passait devant la règle qui le masque. Il n'apparaît plus que sur petit écran (≤ 48rem).

## v1.1.0
Menu **Réglages** dans l'en-tête de chaque page, par défaut (version mineure : rien à changer dans les applis pour l'avoir).

- Icône d'engrenage à droite de l'en-tête (nouveau bloc `settings` de `ui/base.html`, macro `settings_menu`) : **taille du texte** (Normale, Grande 112,5 %, Très grande 125 %), **thème** (Auto, Clair, Sombre) et, si l'appli en propose plusieurs, **langue**.
- Taille du texte : `<html data-text-size="large" | "xlarge">`, appliquée avant l'affichage par `ui-kit.js`, gardée dans `localStorage` (« text_size »). Toute la charte est en `rem` et suit ; une taille en `px` dans une appli ne suit pas.
- Langue : `setup(languages=("fr", "en"))` (par défaut `("fr",)` : pas de choix). Le choix pose le cookie `lang` (un an) et recharge la page ; `<html lang>` et les textes de la charte (lien d'évitement, menu) suivent. `ui_kit.current_language(request, languages)` donne la langue à l'appli pour ses propres textes ; dans les gabarits, `ui_language(request)`.
- Pour retirer le menu d'une page : `{% block settings %}{% endblock %}`.

Aussi dans cette version (ui-kit#7) :
- Navigation mobile (`.ui-nav-toggle` + `ui-kit.js`) : sur petit écran (`<= 48rem`), un bouton « Menu » déplie la navigation verticalement au lieu de tronquer les liens en défilement horizontal ; sans script, la navigation reste visible sur sa propre ligne.
- Grille de cartes (`.ui-grid`) : `auto-fit` à la place de `auto-fill` pour éviter une colonne vide sur 3 cartes ; `.ui-card` aligne automatiquement le bouton final en bas.
- Mise en page bornée : `.ui-body--narrow` limite `.ui-container` à `72rem` pour les applis de contenu ; nouvelle variante `.ui-progress--full` ; bandeau compact sur mobile.

## v1.0.0
Nouvelle charte, dense et précise, pour afficher plus de données : une charte d'instrument. **Version majeure** : couleurs, tailles et rayon changent partout. Aucune classe ni aucun bloc n'est renommé ou retiré : les gabarits existants s'affichent, plus serrés.

### Couleurs
- Fond graphite neutre (`#e6e9ec`, panneaux blancs ; sombre `#0a0e12` / `#11171d`), filets de 1 px.
- **Plus de cyan.** Chaque appli a sa couleur, pour ses actions et pour ce qui est choisi (page courante, onglet, ligne, filtre actif, focus) : `setup(app_color=…)` pose `<html data-app="…">`. Météo `meteo` bleu `#1a4589`, Journal `journal` vert `#1a5132`, Connaissances `connaissances` indigo `#4a3c96` ; réservées à de futures applis : `olive`, `bordeaux`, `prune`. Sans `app_color` : le bleu. Texte à 7:1 au moins sur les panneaux, dans les deux thèmes.
- Administration en graphite : classe `ui-zone--admin` (sur `body` par le bloc `body_class`, ou sur une partie de page) ; étiquette `ui-zone-label` (« Gestion ») dans l'en-tête.
- En-tête : barre de 3 px et pictogramme à la couleur de l'appli.
- Couleurs de données : catégories `--ui-data-1` à `--ui-data-7` (Okabe et Ito, lisibles par les daltoniens), échelle continue `--ui-seq-1` à `--ui-seq-6` (avec `--ui-seq-text-light` / `--ui-seq-text-dark`), adaptée au thème sombre.
- `--ui-color-active` et `--ui-color-accent` valent maintenant la couleur de l'appli ; nouvelle variable `--ui-color-app`.

### Tailles et densité
- Texte courant 14 px, données 13 px, libellés 12 px, nouvelle taille `--ui-text-2xs` (11 px, axes) ; titres : `h1` 20 px, `h2` 16 px, `h3` 14 px.
- Densité compacte par défaut : contrôles et lignes de tableau de 28 px (`--ui-control-height`, nouvelle `--ui-row-height`), en-tête de 40 px, rayon de 2 px. `setup(density="comfortable" | "dense")` ou `data-density` sur un conteneur ; `ui-compact` vaut désormais `dense`. Écran tactile : commandes à 44 px.
- Pages pleine largeur jusqu'à 1 920 px (`--ui-container: 120rem`) ; le texte des pages reste à 72 caractères par ligne.

### Composants
- Tableaux : une ligne par `--ui-row-height`, en-tête collant, `aria-sort` affiché (▲ ▼), unités en `<small>` dans l'en-tête ; `ui-table--dense` (24 px) ; `ui-table-wrap` pour un tableau qui défile.
- Nouveaux : `ui-panel` (macro `panel`), `ui-filterbar` et `ui-chip` (macro `chip`), `ui-readouts` (macro `readouts`), `ui-statusbar` (macro `statusbar`), `ui-dot`.
- `/_charte` : couleurs des applis, choix du thème et de la densité, composants de données.

### Pour passer à la 1.0 dans une appli
1. `@v1.0.0`, `uv lock`, et `app_color` dans l'appel à `setup`.
2. Pages d'administration : `{% block body_class %} ui-zone--admin{% endblock %}` et `<span class="ui-zone-label">Gestion</span>` dans l'en-tête.
3. Revoir les styles locaux qui supposent l'ancienne taille de texte (16 px) ou le cyan, puis vérifier `/_charte` et les écrans clés en clair et en sombre.
4. Page sans gabarit (meteo-planeur) : `data-app="meteo"` sur `<html>`.

## v0.5.0
Publiée à la place de la v0.4.0 : le tag `v0.4.0` a été posé avant le merge de la PR ui-kit#4 et désigne donc le code de la v0.3.1 (ne pas l'utiliser).

Bandeau et version de l'appli, jusqu'ici recopiés dans chaque appli avec des contournements (`order: -1`, couleurs en dur). Aucune classe ni bloc existant n'est renommé ; une page qui ne remplit pas les nouveaux blocs est rendue à l'identique.
- Nouveau bloc `banner` dans `ui/base.html`, juste avant l'en-tête, et macro `banner(title, text, kind="test", sticky=False)` : classe `ui-banner`, variantes `--test` (application en test, jaune de signalisation identique dans les deux thèmes, texte à 11:1), `--info` (annonce, par exemple une nouvelle version en ligne) et `--sticky`. Accepte un contenu riche avec `{% call %}`.
- Nouveau bloc `brand_end`, juste après le nom de l'appli, hors du lien, et macro `version(number, title=None)` : classe `ui-brand__version`, petite et discrète, chiffres à chasse fixe.
- Nouvelles variables `--ui-color-test-bg`, `--ui-color-test-text`, `--ui-color-test-border`.

## v0.3.1
Correctifs, constatés en habillant meteo-planeur (interface Alpine.js).
- Les éléments `<template>` (gabarits d'Alpine, de Vue…) restent masqués et ne comptent plus comme premier ou dernier élément d'un composant. Avant, `.ui-range__ticks > *` en faisait une graduation invisible de plus, qui décalait toutes les graduations par rapport au curseur ; même défaut pour les légendes (`ui-legend__ticks`) et la bordure du dernier bouton de `ui-segmented`.
- La longueur de ligne des paragraphes (`--ui-measure`, 70 caractères) ne s'applique plus qu'au contenu des pages (`.ui-main p`) : dans une interface d'application, un paragraphe occupe la largeur de son bloc.

## v0.3.0
Composants d'application, pour les interfaces riches comme meteo-planeur (carte, graphiques, réglages). L'état passe par les attributs d'accessibilité (`aria-selected`, `aria-pressed`, `aria-expanded`, `aria-current`) : ils marchent avec n'importe quel JavaScript (Alpine…) comme avec des pages sans script. Aucune classe existante n'est renommée.
- La couleur de l'élément actif (`--ui-color-active`) passe du magenta au **cyan** (`#005761` en clair, `#5fd0dc` en sombre, 7:1 de contraste au moins) : sur les écrans de cockpit, le cyan marque les valeurs choisies par le pilote, et il se distingue nettement du bleu des boutons.
- `ui-tabs` (macro `tabs`) : onglets, choisi souligné en cyan.
- `ui-segmented` (macro `segmented`) : choix exclusif par boutons `aria-pressed` ou boutons radio ; variantes `--sm` et `--spaced` (boutons séparés sur deux lignes, pour les journées).
- `ui-menu` (macro `menu`) : menu déroulant, en `<details>` sans script ou piloté par `aria-expanded` ; éléments `ui-menu__item`, séparateur `ui-menu__sep`.
- `ui-range` (macro `slider`) : curseur cyan, graduations `ui-range__ticks` ; `ui-stepper` pour l'encadrer de boutons précédent / suivant.
- `ui-legend` (macro `legend`) : légende de carte, échelle en dégradé avec graduations ou catégories à pastilles.
- `ui-toolbar` : barre de réglages ; `ui-progress` (macro `progress`) : progression, déterminée ou non ; `ui-check` : cases à cocher ; `ui-select` : liste déroulante ; `ui-dialog` : fenêtre modale.
- Boutons `ui-btn--sm` et `ui-btn--icon`.
- Mise en page plein écran : `ui-body--app` (nouveau bloc `body_class` dans `ui/base.html`), `ui-split`, `ui-fill`, `ui-pane`, `ui-overlay--*` pour poser une légende sur une carte. Page de démonstration `/_charte/plein-ecran`.
- Nouveau bloc `header_end` et classe `ui-header__end` pour des commandes dans l'en-tête.
- Choix du thème : macro `theme_switch` et script `ui-kit.js` (chargé par `ui/base.html`, sans dépendance) qui applique le thème mémorisé avant l'affichage et ferme les menus par un clic à l'extérieur ou Échap. Clé `localStorage` « theme », la même que meteo-planeur.
- Nouvelle variable `--ui-shadow-overlay`, réservée aux éléments flottants (menus, fenêtres).

## v0.2.0
Nouvelle identité, sobre et dense, inspirée de l'aéronautique. Aucune classe ni variable existante n'est renommée ou supprimée.
- Couleurs : encre marine, fond gris froid, bleu pour les liens et les actions ; thème sombre « cockpit de nuit ».
- Magenta réservé à ce qui est actif (convention des écrans de cockpit) : page courante, ligne de tableau sélectionnée (`<tr aria-selected="true">`), focus clavier. Nouvelles variables `--ui-color-active` et `--ui-color-active-bg`.
- Police IBM Plex Sans intégrée (licence OFL, aucun appel externe) : zéro sans barre, I majuscule à empattements, chiffres à chasse fixe ; échelle typographique resserrée.
- Contrastes renforcés : texte et texte secondaire au niveau AAA (7:1 au moins) dans les deux thèmes, bordures des champs à 3:1 au moins.
- Panneaux plats (sans ombre), un seul rayon de 4 px ; en-tête de 3 rem, page courante soulignée, navigation qui défile sur petit écran.
- Nouveau composant `ui-data` et macro `data` : libellé, valeur, unité, en grille ou en liste.
- Nouvelle classe `ui-compact` : espacements et hauteur des contrôles réduits.
- Nouveaux instruments, avec les conventions du cockpit :
  - `ui-gauge` et macro `gauge` : jauge graduée à arcs colorés et index, lue comme un anémomètre (`role="meter"`) ;
  - `ui-wind` et macro `wind` : flèche de vent orientée selon la convention météo, « 250° / 15 kt », rafales en `G`.
- Nombres à la française dans les macros (virgule décimale, espace fine pour les milliers).
- État vide illustré par la silhouette de planeur.
- Choix du thème possible avec `<html data-theme="light|dark">` (sinon celui du système).
- Nouvelles variables : `--ui-color-surface-2`, `--ui-color-border-strong`, `--ui-text-xs`, `--ui-measure`, `--ui-control-height`, `--ui-header-height`.
- Pictogramme planeur dans l'en-tête et l'icône d'onglet.

## v0.1.0
- Première version : jetons de design (clair et sombre), mise en page, en-tête et navigation, boutons, cartes, messages, champs de formulaire, tableaux, pastilles, état vide.
- Page de démonstration `/_charte`.
