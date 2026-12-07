# ui-kit

Charte graphique commune à toutes les applis de la plateforme : variables CSS, composants, gabarit de page Jinja.

## Installation dans une appli

Dans le `pyproject.toml` de l'appli (c'est déjà fait par `app-template`) :

```toml
dependencies = ["ui-kit @ git+https://github.com/Duval-Corentin/ui-kit@v1.0.0"]
```

Le dépôt doit être **public** pour que l'installation fonctionne sans jeton, dans la CI comme dans Docker. Il ne contient que du CSS et des gabarits.

## Utilisation

```python
from ui_kit import NavItem, setup

templates = setup(
    app,
    templates_dir,
    app_name="Budget",
    nav=[NavItem("Accueil", "/"), NavItem("Comptes", "/comptes")],
    app_color="journal",  # meteo, journal, connaissances ; olive, bordeaux, prune pour de futures applis
    current_user=auth.current_user,  # appli avec gestion des accès : nom et déconnexion dans l'en-tête
    logout_url="https://auth.planeur.tech/logout",
)
```

```html+jinja
{% extends "ui/base.html" %}
{% import "ui/macros.html" as ui_c %}
{% block content %}
  <h1>Mes comptes</h1>
  {% call ui_c.card("Solde") %}1 250 €{% endcall %}
  {{ ui_c.button("Ajouter", href="/comptes/nouveau") }}
{% endblock %}
```

La page **`/_charte`** de chaque appli montre tous les composants. Elle sert à vérifier le rendu après une mise à jour.

## Contenu

- `static/ui-kit.css` : jetons de design (couleurs, typographie, espacements, avec thème sombre automatique) et composants `ui-*`.
- `templates/ui/base.html` : structure de page (en-tête, navigation, contenu, pied de page). Blocs : `title`, `head`, `body_class`, `banner`, `nav`, `brand_end`, `header_end`, `settings`, `user`, `flash`, `content`, `footer`, `scripts`.
- `templates/ui/macros.html` : `button`, `card`, `alert`, `field`, `badge`, `data`, `gauge`, `wind`, `empty`, `banner`, `version`, `panel`, `readouts`, `chip`, `statusbar`, `settings_menu`, `user_menu`, et pour les applications riches `tabs`, `segmented`, `menu`, `slider`, `legend`, `progress`, `theme_switch`.
- `static/ui-kit.js` : choix du thème et fermeture des menus, sans dépendance (chargé par `ui/base.html`).
- `static/fonts/` : police IBM Plex Sans (licence OFL).

## Repères de la charte

- Charte d'instrument, dense et précise : fond graphite, filets de 1 px, rayon de 2 px, données en 13 px à chasse fixe, lignes de 28 px.
- **Une couleur par appli** (`setup(app_color=…)`, `<html data-app>`) : actions et ce qui est choisi (page courante, ligne `<tr aria-selected="true">`, filtre actif, focus). Jamais pour décorer.
- **Administration en graphite** : `{% block body_class %} ui-zone--admin{% endblock %}`, et `<span class="ui-zone-label">Gestion</span>` dans l'en-tête.
- Données : `--ui-data-1` à `7` pour des catégories, `--ui-seq-1` à `6` pour une valeur continue (vario, plafond).
- Densité : compacte par défaut, `setup(density="comfortable" | "dense")` ou `data-density` sur un conteneur.
- Écran d'appli : `ui-panel` (titre et commandes), `ui-filterbar` et `ui-chip`, `ui-table` dans `ui-table-wrap`, `ui-readouts`, `ui-statusbar`.
- Valeurs chiffrées : `ui_c.data([("Plafond", "2 150", "m")])`, ou la classe `num` dans les tableaux.
- Instruments : `ui_c.gauge("Vent au sol", 18, "kt", max=40, step=5, zones=[(0, 15, "success"), (15, 25, "warning"), (25, 40, "danger")])` et `ui_c.wind(250, 15, gust=25)`.
- Application en test : `{% block banner %}{{ ui_c.banner("⚠ Application en test.", "Ne vous fiez pas à ces données.") }}{% endblock %}` (jaune de signalisation, le même dans les deux thèmes) ; `kind="info"` pour une annonce, `sticky=True` pour qu'il reste en haut. Version à côté du nom : `{% block brand_end %}{{ ui_c.version("1.2.0", title="Commit abc1234") }}{% endblock %}`. Une page sans gabarit (SPA) utilise directement les classes `ui-banner ui-banner--test` et `ui-brand__version`.
- Thème : celui du système par défaut ; `<html data-theme="dark">` ou `"light"` pour l'imposer. La macro `theme_switch()` affiche le choix Auto / Clair / Sombre.
- **Menu Réglages** dans l'en-tête de chaque page (bloc `settings`) : taille du texte (`<html data-text-size>`, qui multiplie la taille de la racine : celle-ci grandit d'elle-même au-delà de 1 600 px de large, jusqu'à 150 % à 3 840 px), thème, et langue si l'appli en déclare plusieurs (`setup(languages=("fr", "en"))`, cookie `lang`, `ui_kit.current_language(request, languages)` côté appli). Vider le bloc pour le retirer.
- **Utilisateur connecté**, tout à droite de l'en-tête (bloc `user`) : `setup(current_user=…, logout_url=…)`. Nom affiché (sinon pseudo) et menu avec « Se déconnecter » ; rien pour un visiteur anonyme ni sans `current_user` (appli publique). Une page sans gabarit utilise les classes `ui-menu ui-user`, `ui-user__button`, `ui-user__icon`, `ui-user__name`, `ui-user__who` (voir la macro `user_menu`).
- Application plein écran (carte, tableau de bord) : `{% block body_class %} ui-body--app{% endblock %}`, puis `ui-toolbar`, `ui-split` (`ui-fill` + `ui-pane`) et `ui-overlay--bottom-left` pour une légende sur la carte. Exemple complet sur `/_charte/plein-ecran`.
- Composants pilotés en JavaScript : l'état se donne par les attributs ARIA (`aria-selected` pour un onglet, `aria-pressed` pour un choix, `aria-expanded` pour un menu, `aria-current` pour une graduation), jamais par une classe.

## Publier une nouvelle version

1. Dans la PR : augmenter la version dans `pyproject.toml` **et** `src/ui_kit/__init__.py`, et ajouter sa section `## vX.Y.Z` en tête de `CHANGELOG.md` (sous « Non publié »). La CI de la PR le vérifie (job « Version ») ; elle prévient si la version a déjà son tag, car rien ne serait publié.
2. Merger. Une fois la CI de `main` réussie, `.github/workflows/release.yml` crée le tag `vX.Y.Z` et la release GitHub avec la section du CHANGELOG. Personne ne pose de tag à la main.
3. Dans chaque appli, une PR change `@v0.1.0` en `@v0.2.0`, lance `uv lock`, et vérifie `/_charte`.

Versionnement : **correctif** (0.1.x) pour un ajustement visuel, **mineure** (0.x.0) pour un nouveau composant, **majeure** pour un changement qui casse les gabarits existants (classe renommée, bloc supprimé).
