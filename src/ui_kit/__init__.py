"""Charte graphique commune de la plateforme.

Utilisation dans une appli FastAPI (ou Starlette) :

    from ui_kit import NavItem, setup

    templates = setup(
        app,
        templates_dir=Path(__file__).parent / "templates",
        app_name="Budget",
        nav=[NavItem("Accueil", "/"), NavItem("Comptes", "/comptes")],
        app_color="journal",
    )

Les gabarits de l'appli étendent ensuite ``ui/base.html`` et importent les
composants de ``ui/macros.html``.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from jinja2 import ChoiceLoader, Environment, FileSystemLoader, select_autoescape
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

__version__ = "1.1.1"

PACKAGE_DIR = Path(__file__).resolve().parent
STATIC_DIR = PACKAGE_DIR / "static"
TEMPLATES_DIR = PACKAGE_DIR / "templates"
STATIC_URL = "/_ui"
DEMO_URL = "/_charte"

# Couleur de chaque appli (<html data-app>) ; olive, bordeaux, prune : pour de futures applis.
# L'administration n'a pas de couleur d'appli : elle prend la classe ui-zone--admin (graphite).
APP_COLORS = ("meteo", "journal", "connaissances", "olive", "bordeaux", "prune")
DENSITIES = ("comfortable", "compact", "dense")
# Langues du menu Réglages ; chaque appli déclare les siennes (setup(languages=…)).
LANGUAGES = {"fr": "Français", "en": "English"}
# Cookie de la langue choisie (posé par ui-kit.js, lu par current_language) : un an, tout le site
LANGUAGE_COOKIE = "lang"
# Textes de la charte elle-même (lien d'évitement, menu Réglages), dans chaque langue de LANGUAGES
TEXTS = {
    "fr": {
        "skip": "Aller au contenu",
        "nav": "Navigation principale",
        "menu": "Menu",
        "settings": "Réglages",
        "text_size": "Taille du texte",
        "sizes": (("normal", "Normale"), ("large", "Grande"), ("xlarge", "Très grande")),
        "theme": "Thème",
        "themes": (("auto", "Auto"), ("light", "Clair"), ("dark", "Sombre")),
        "language": "Langue",
    },
    "en": {
        "skip": "Skip to content",
        "nav": "Main navigation",
        "menu": "Menu",
        "settings": "Settings",
        "text_size": "Text size",
        "sizes": (("normal", "Normal"), ("large", "Large"), ("xlarge", "Extra large")),
        "theme": "Theme",
        "themes": (("auto", "Auto"), ("light", "Light"), ("dark", "Dark")),
        "language": "Language",
    },
}

__all__ = [
    "APP_COLORS",
    "DEMO_URL",
    "DENSITIES",
    "LANGUAGES",
    "LANGUAGE_COOKIE",
    "STATIC_URL",
    "NavItem",
    "__version__",
    "current_language",
    "setup",
]


@dataclass(frozen=True)
class NavItem:
    """Lien de la barre de navigation principale."""

    label: str
    href: str


def current_language(request: Request | None, languages: tuple[str, ...] = ("fr",)) -> str:
    """Langue de la page : celle du cookie ``lang`` si l'appli la propose, sinon la première de
    ``languages``. Sert au gabarit de base et aux applis traduites (choix des textes)."""
    chosen = request.cookies.get(LANGUAGE_COOKIE) if request is not None else None
    return chosen if chosen in languages else languages[0]


def setup(
    app: Starlette,
    templates_dir: str | Path,
    *,
    app_name: str,
    nav: list[NavItem] | None = None,
    demo: bool = True,
    app_color: str | None = None,
    density: str | None = None,
    languages: tuple[str, ...] = ("fr",),
) -> Jinja2Templates:
    """Branche la charte sur l'appli et renvoie le moteur de gabarits.

    - sert les fichiers statiques de la charte sous ``/_ui`` ;
    - cherche les gabarits d'abord dans ``templates_dir`` (l'appli), puis dans la charte ;
    - expose la variable ``ui`` à tous les gabarits (nom de l'appli, navigation, version,
      couleur de l'appli et densité, posées sur ``<html>`` par ``ui/base.html``) ;
    - ``app_color`` : une des ``APP_COLORS`` (sinon le bleu par défaut) ; ``density`` : une des
      ``DENSITIES`` (sinon compacte) ;
    - ``languages`` : langues de l'interface de l'appli, la première par défaut ; le menu Réglages
      (en-tête, bloc ``settings``) ne propose de changer de langue que s'il y en a plusieurs ;
    - si ``demo``, ajoute la page ``/_charte`` qui montre tous les composants,
      et ``/_charte/plein-ecran`` pour la mise en page plein écran.
    """
    if app_color is not None and app_color not in APP_COLORS:
        raise ValueError(f"app_color inconnue : {app_color!r} (attendue : {', '.join(APP_COLORS)})")
    if density is not None and density not in DENSITIES:
        raise ValueError(f"density inconnue : {density!r} (attendue : {', '.join(DENSITIES)})")
    unknown = [code for code in languages if code not in LANGUAGES]
    if not languages or unknown:
        raise ValueError(f"languages inconnues : {unknown!r} (attendues : {', '.join(LANGUAGES)})")

    app.mount(STATIC_URL, StaticFiles(directory=STATIC_DIR), name="ui_static")

    env = Environment(
        loader=ChoiceLoader(
            [
                FileSystemLoader(str(templates_dir)),
                FileSystemLoader(str(TEMPLATES_DIR)),
            ]
        ),
        autoescape=select_autoescape(["html", "xml"]),
    )
    env.globals["ui"] = {
        "app_name": app_name,
        "nav": list(nav or []),
        "static": STATIC_URL,
        "version": __version__,
        "app_color": app_color,
        "density": density,
        "languages": [(code, LANGUAGES[code]) for code in languages],
        "texts": TEXTS,
    }
    env.globals["ui_language"] = lambda request=None: current_language(request, tuple(languages))
    templates = Jinja2Templates(env=env)

    if demo:

        async def charte(request: Request):
            return templates.TemplateResponse(request, "ui/demo.html")

        async def charte_plein_ecran(request: Request):
            return templates.TemplateResponse(request, "ui/demo_app.html")

        app.add_route(DEMO_URL, charte, include_in_schema=False)
        app.add_route(DEMO_URL + "/plein-ecran", charte_plein_ecran, include_in_schema=False)

    return templates
