from pathlib import Path

import pytest
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.routing import Route
from starlette.testclient import TestClient

import ui_kit
from ui_kit import NavItem, setup


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    (tmp_path / "page.html").write_text(
        '{% extends "ui/base.html" %}'
        '{% import "ui/macros.html" as ui_c %}'
        "{% block content %}<h1>Bonjour</h1>{{ ui_c.button('OK') }}{% endblock %}",
        encoding="utf-8",
    )

    async def page(request: Request):
        return templates.TemplateResponse(request, "page.html")

    app = Starlette(routes=[Route("/", page), Route("/comptes", page)])
    templates = setup(
        app,
        tmp_path,
        app_name="Démo",
        nav=[NavItem("Accueil", "/"), NavItem("Comptes", "/comptes")],
    )
    return TestClient(app)


def test_page_extends_base_layout(client: TestClient) -> None:
    html = client.get("/").text
    assert "<h1>Bonjour</h1>" in html
    assert 'href="/_ui/ui-kit.css?v=' + ui_kit.__version__ in html
    assert "Démo" in html
    assert 'class="ui-btn ui-btn--primary"' in html


def test_current_page_is_marked_in_nav(client: TestClient) -> None:
    html = client.get("/comptes").text
    assert 'href="/comptes" aria-current="page"' in html
    assert 'href="/" aria-current="page"' not in html


def test_static_files_are_served(client: TestClient) -> None:
    response = client.get("/_ui/ui-kit.css")
    assert response.status_code == 200
    assert "--ui-color-accent" in response.text


def test_demo_page_renders_every_component(client: TestClient) -> None:
    html = client.get(ui_kit.DEMO_URL).text
    components = (
        "ui-btn",
        "ui-card",
        "ui-alert",
        "ui-field",
        "ui-table",
        "ui-badge",
        "ui-empty",
        "ui-data",
        "ui-compact",
        "ui-gauge",
        "ui-wind",
        "ui-tabs",
        "ui-segmented",
        "ui-menu",
        "ui-range",
        "ui-legend",
        "ui-progress",
        "ui-check",
        "ui-select",
        "ui-dialog",
        "data-ui-theme",
        "ui-banner--test",
        "ui-banner--info",
        "ui-brand__version",
        "ui-panel",
        "ui-filterbar",
        "ui-chip",
        "ui-table-wrap",
        "ui-statusbar",
        "ui-readouts",
        "ui-zone--admin",
        'data-app="journal"',
        "--ui-data-1",
        "--ui-seq-6",
    )
    for css_class in components:
        assert css_class in html


def test_data_macro_renders_label_value_and_unit(tmp_path: Path) -> None:
    (tmp_path / "donnees.html").write_text(
        '{% import "ui/macros.html" as ui_c %}'
        '{{ ui_c.data([("Plafond", "2 150", "m"), ("Début", "11 h 30")], layout="list") }}',
        encoding="utf-8",
    )
    app = Starlette()
    templates = setup(app, tmp_path, app_name="Démo", demo=False)
    html = templates.get_template("donnees.html").render()
    assert 'class="ui-data ui-data--list"' in html
    assert "<dt>Plafond</dt>" in html
    assert '<span class="ui-data__value">2 150</span><span class="ui-data__unit">m</span>' in html
    assert '<span class="ui-data__value">11 h 30</span></dd>' in html


def test_font_and_mark_are_served(client: TestClient) -> None:
    for path in ("fonts/ibm-plex-sans.woff2", "fonts/OFL.txt", "mark.svg"):
        assert client.get(f"/_ui/{path}").status_code == 200, path
    css = client.get("/_ui/ui-kit.css").text
    assert '[data-theme="dark"]' in css
    assert "--ui-color-active" in css


def test_gauge_and_wind_macros(tmp_path: Path) -> None:
    (tmp_path / "instruments.html").write_text(
        '{% import "ui/macros.html" as ui_c %}'
        '{{ ui_c.gauge("Vent", 18, "kt", max=40, step=5, zones=[(15, 25, "warning")]) }}'
        "{{ ui_c.wind(50, 12, gust=20) }}",
        encoding="utf-8",
    )
    templates = setup(Starlette(), tmp_path, app_name="Démo", demo=False)
    html = templates.get_template("instruments.html").render()
    assert 'role="meter"' in html and 'aria-valuenow="18"' in html
    assert "--ui-gauge-pos: 45.00%" in html
    assert html.count('class="ui-gauge__tick"') == 9
    assert 'ui-gauge__arc--warning" style="--from: 37.50%; --to: 62.50%"' in html
    assert html.count('class="ui-gauge__ticks"') == 1 and ">40</span>" in html
    assert "--ui-wind-dir: 50deg" in html
    assert "050° / 12G20 kt" in html
    assert 'aria-label="Vent du 50°, 12 kt, rafales 20 kt"' in html


def test_numbers_are_written_the_french_way(tmp_path: Path) -> None:
    (tmp_path / "n.html").write_text(
        '{% import "ui/macros.html" as ui_c %}'
        '{{ ui_c.gauge("Plafond", 2150, max=3500, step=500) }}',
        encoding="utf-8",
    )
    html = setup(Starlette(), tmp_path, app_name="Démo", demo=False).get_template("n.html").render()
    assert "2\u202f150</span>" in html
    assert ">3\u202f500</span>" in html


def test_full_screen_demo_uses_app_layout(client: TestClient) -> None:
    html = client.get(ui_kit.DEMO_URL + "/plein-ecran").text
    assert 'class="ui-body ui-body--app"' in html
    for css_class in (
        "ui-toolbar",
        "ui-split",
        "ui-fill",
        "ui-pane",
        "ui-overlay",
        "ui-header__end",
    ):
        assert css_class in html
    assert client.get("/_ui/ui-kit.js").status_code == 200
    assert "/_ui/ui-kit.js?v=" in html


def test_application_macros(tmp_path: Path) -> None:
    (tmp_path / "app.html").write_text(
        '{% import "ui/macros.html" as ui_c %}'
        '{{ ui_c.tabs([("Carte", "/carte"), ("Manuel", "/manuel")], current="/manuel") }}'
        '{{ ui_c.segmented("modele", [("arome", "AROME"), ("arpege", "ARPEGE")], "arpege") }}'
        '{{ ui_c.slider("heure", "Heure", max=2, value=1, ticks=["10", "11", "12"]) }}'
        '{{ ui_c.legend("Niveau", items=[("Faible", "#f3c27a")]) }}'
        '{{ ui_c.progress("Préparation") }}',
        encoding="utf-8",
    )
    html = (
        setup(Starlette(), tmp_path, app_name="Démo", demo=False).get_template("app.html").render()
    )
    assert '<a href="/manuel" aria-current="page">Manuel</a>' in html
    assert '<a href="/carte">Carte</a>' in html
    assert 'value="arpege" checked>ARPEGE' in html
    assert 'value="arome">AROME' in html
    assert '<span aria-current="true">11</span>' in html
    assert 'style="--swatch: #f3c27a"' in html
    assert '<progress class="ui-progress" aria-label="Préparation" max="100"></progress>' in html


def test_templates_ignored_by_components(client: TestClient) -> None:
    """Les <template> d'Alpine ne comptent ni comme graduation, ni comme premier ou dernier."""
    css = client.get("/_ui/ui-kit.css").text
    assert "template { display: none !important; }" in css
    assert ".ui-range__ticks > :not(template)" in css and ".ui-range__ticks > *" not in css
    assert ".ui-legend__ticks > :nth-last-child(1 of :not(template))" in css
    assert ".ui-main p { max-width: var(--ui-measure); }" in css


def test_banner_and_version_blocks(tmp_path: Path) -> None:
    """Bandeau avant l'en-tête et version juste après le nom, sans contournement dans l'appli."""
    (tmp_path / "page.html").write_text(
        '{% extends "ui/base.html" %}'
        '{% import "ui/macros.html" as ui_c %}'
        '{% block banner %}{{ ui_c.banner("⚠ Application en test.", "Données non fiables.") }}'
        "{% endblock %}"
        '{% block brand_end %}{{ ui_c.version("1.2.0", title="Commit abc1234") }}{% endblock %}',
        encoding="utf-8",
    )
    html = (
        setup(Starlette(), tmp_path, app_name="Démo", demo=False).get_template("page.html").render()
    )
    banner = '<div class="ui-banner ui-banner--test" role="note">'
    assert banner in html
    assert '<strong class="ui-banner__title">⚠ Application en test.</strong>' in html
    assert "<span>Données non fiables.</span>" in html
    assert html.index(banner) < html.index('<header class="ui-header">')
    version = '<small class="ui-brand__version" title="Commit abc1234">v1.2.0</small>'
    assert version in html
    assert html.index("</a>") < html.index(version) < html.index('<nav class="ui-nav"')


def test_banner_macro_kinds(tmp_path: Path) -> None:
    (tmp_path / "b.html").write_text(
        '{% import "ui/macros.html" as ui_c %}'
        '{% call ui_c.banner(kind="info", sticky=True) %}Nouvelle <b>version</b>{% endcall %}',
        encoding="utf-8",
    )
    html = setup(Starlette(), tmp_path, app_name="Démo", demo=False).get_template("b.html").render()
    assert 'class="ui-banner ui-banner--info ui-banner--sticky" role="status"' in html
    assert "<span>Nouvelle <b>version</b></span>" in html
    assert "ui-banner__title" not in html


def test_empty_blocks_change_nothing(client: TestClient) -> None:
    html = client.get("/").text
    assert "ui-banner" not in html
    assert "ui-brand__version" not in html


def _render(tmp_path: Path, source: str, **options) -> str:
    (tmp_path / "t.html").write_text(source, encoding="utf-8")
    templates = setup(Starlette(), tmp_path, app_name="Démo", demo=False, **options)
    return templates.get_template("t.html").render()


def test_app_color_and_density_on_html(tmp_path: Path) -> None:
    html = _render(tmp_path, '{% extends "ui/base.html" %}', app_color="journal", density="dense")
    assert '<html lang="fr" data-app="journal" data-density="dense">' in html


def test_no_app_color_by_default(tmp_path: Path) -> None:
    html = _render(tmp_path, '{% extends "ui/base.html" %}')
    assert '<html lang="fr">' in html


@pytest.mark.parametrize("option", [{"app_color": "cyan"}, {"density": "aéré"}])
def test_unknown_app_color_or_density_is_refused(tmp_path: Path, option: dict) -> None:
    with pytest.raises(ValueError):
        setup(Starlette(), tmp_path, app_name="Démo", demo=False, **option)


def test_every_app_color_is_defined_in_both_themes(client: TestClient) -> None:
    css = client.get("/_ui/ui-kit.css").text
    for color in ui_kit.APP_COLORS:
        rule = css.split(f'[data-app="{color}"]', 1)[1].split("}", 1)[0]
        for var in ("--ui-app-l:", "--ui-app-d:", "--ui-app-tl:", "--ui-app-td:"):
            assert var in rule, (color, var)
    assert ".ui-zone--admin { --ui-app-l: #3b4650;" in css
    assert "cyan" not in css.lower()


def test_data_macros(tmp_path: Path) -> None:
    html = _render(
        tmp_path,
        '{% import "ui/macros.html" as ui_c %}'
        '{{ ui_c.readouts([("Plafond", 2150, "m", "+150 m", "success"), ("Vent", "250°/15")]) }}'
        '{% call ui_c.panel("Vols", meta="4 vols", flush=True) %}<table></table>{% endcall %}'
        '{{ ui_c.chip("Durée > 1 h", name="duree") }}'
        '{{ ui_c.statusbar([("OGN reçu", "success"), "Collecteur"], end="v1") }}',
    )
    value = '<dd class="ui-readout__value">2 150<span class="ui-readout__unit">m</span></dd>'
    assert value in html  # espace fine insécable entre les milliers
    assert '<dd class="ui-readout__note ui-readout__note--success">+150 m</dd>' in html
    assert '<dd class="ui-readout__value">250°/15</dd>' in html
    assert '<h2 class="ui-panel__title">Vols</h2><span class="ui-panel__meta">4 vols</span>' in html
    assert 'class="ui-panel__body ui-panel__body--flush"' in html
    assert 'aria-label="Retirer le filtre Durée &gt; 1 h"' in html
    items = '<span class="ui-statusbar__item--success">OGN reçu</span><span>Collecteur</span>'
    assert items in html
    assert '<span class="ui-statusbar__end">v1</span>' in html


def test_mobile_nav_toggle_and_layout_helpers(client: TestClient) -> None:
    html = client.get("/").text
    assert 'class="ui-btn ui-btn--secondary ui-btn--sm ui-nav-toggle"' in html
    assert 'aria-controls="ui-nav"' in html
    css = client.get("/_ui/ui-kit.css").text
    assert ".ui-body--narrow .ui-container" in css
    assert ".ui-progress--full" in css
    assert "repeat(auto-fit, minmax(17rem, 1fr))" in css
    js = client.get("/_ui/ui-kit.js").text
    assert "uiCollapsible" in js and "ui-nav-toggle" in js


def test_settings_menu_is_in_every_page(client: TestClient) -> None:
    html = client.get("/").text
    assert 'class="ui-menu ui-settings"' in html and 'aria-label="Réglages"' in html
    assert 'data-ui-text-size="large"' in html and 'data-ui-theme="dark"' in html
    assert "data-ui-lang" not in html  # une seule langue : pas de choix de langue


def test_settings_menu_offers_languages_and_follows_the_cookie(tmp_path: Path) -> None:
    (tmp_path / "page.html").write_text('{% extends "ui/base.html" %}', encoding="utf-8")

    async def page(request: Request):
        return templates.TemplateResponse(request, "page.html")

    app = Starlette(routes=[Route("/", page)])
    templates = setup(app, tmp_path, app_name="Démo", demo=False, languages=("fr", "en"))
    client = TestClient(app)
    html = client.get("/").text
    assert '<html lang="fr"' in html and 'data-ui-lang="en"' in html and "Taille du texte" in html
    client.cookies.set("lang", "en")
    html = client.get("/").text
    assert '<html lang="en"' in html and "Text size" in html and "Skip to content" in html
    assert 'data-ui-lang="en" lang="en" aria-pressed="true"' in html
    client.cookies.set("lang", "de")  # langue non proposée : la première
    assert '<html lang="fr"' in client.get("/").text


def test_settings_block_can_be_emptied(tmp_path: Path) -> None:
    html = _render(tmp_path, '{% extends "ui/base.html" %}{% block settings %}{% endblock %}')
    assert "ui-settings" not in html


def test_unknown_language_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        setup(Starlette(), tmp_path, app_name="Démo", demo=False, languages=("fr", "de"))
    with pytest.raises(ValueError):
        setup(Starlette(), tmp_path, app_name="Démo", demo=False, languages=())


def test_text_sizes_are_defined(client: TestClient) -> None:
    css = client.get("/_ui/ui-kit.css").text
    js = client.get("/_ui/ui-kit.js").text
    assert ':root[data-text-size="large"]' in css and ':root[data-text-size="xlarge"]' in css
    assert "--ui-text-scale: 1.125" in css and "--ui-text-scale: 1.25" in css
    assert '"text_size"' in js and "uiLang" in js


def test_root_text_grows_on_large_screens(client: TestClient) -> None:
    css = client.get("/_ui/ui-kit.css").text
    # 100 % jusqu'à 1 600 px de large, puis selon la largeur, au plus 150 %,
    # multiplié par la taille choisie dans les Réglages
    assert "font-size: calc(clamp(100%, 65% + 0.35vw, 150%) * var(--ui-text-scale, 1));" in css


def test_nav_toggle_is_hidden_on_large_screens(client: TestClient) -> None:
    css = client.get("/_ui/ui-kit.css").text
    # deux classes : plus fort que .ui-btn, défini plus loin dans la feuille
    hide = css.index(".ui-header .ui-nav-toggle { display: none; }")
    show = css.index(".ui-nav-toggle:not([hidden]) { display: inline-flex;")
    assert hide < show


class _User:
    def __init__(self, username: str, display_name: str) -> None:
        self.username = username
        self.display_name = display_name


LOGOUT = "https://auth.exemple.fr/logout"


def _user_client(tmp_path: Path, logout_url: str | None = LOGOUT) -> TestClient:
    """Appli dont l'utilisateur vient des en-têtes « X-Test-User » (pseudo) et « X-Test-Name »."""
    (tmp_path / "page.html").write_text('{% extends "ui/base.html" %}', encoding="utf-8")

    async def page(request: Request):
        return templates.TemplateResponse(request, "page.html")

    def current_user(request: Request) -> _User | None:
        username = request.headers.get("x-test-user")
        if not username:
            return None
        return _User(username, request.headers.get("x-test-name", ""))

    app = Starlette(routes=[Route("/", page)])
    templates = setup(
        app, tmp_path, app_name="Démo", current_user=current_user, logout_url=logout_url
    )
    return TestClient(app)


def test_logged_user_and_logout_in_header(tmp_path: Path) -> None:
    client = _user_client(tmp_path)
    html = client.get("/", headers={"x-test-user": "lea", "x-test-name": "Lea Martin"}).text
    assert 'class="ui-menu ui-user"' in html
    assert '<span class="ui-user__name">Lea Martin</span>' in html
    assert "Connecté en tant que <strong>Lea Martin</strong>" in html and "(lea)" in html
    assert 'href="https://auth.exemple.fr/logout">Se déconnecter</a>' in html
    # tout à droite : après le menu Réglages
    assert html.index("ui-settings") < html.index("ui-user")


def test_username_when_no_display_name(tmp_path: Path) -> None:
    html = _user_client(tmp_path).get("/", headers={"x-test-user": "lea"}).text
    assert '<span class="ui-user__name">lea</span>' in html and "(lea)" not in html


def test_no_user_shown_to_anonymous_visitors(tmp_path: Path) -> None:
    assert "ui-user" not in _user_client(tmp_path).get("/").text


def test_no_user_without_current_user(client: TestClient) -> None:
    # Appli publique : setup() sans current_user
    assert "ui-user" not in client.get("/").text


def test_no_logout_link_without_logout_url(tmp_path: Path) -> None:
    html = _user_client(tmp_path, logout_url=None).get("/", headers={"x-test-user": "lea"}).text
    assert "ui-user" in html and "Se déconnecter" not in html


def test_user_name_is_escaped(tmp_path: Path) -> None:
    html = _user_client(tmp_path).get("/", headers={"x-test-user": "<b>x</b>"}).text
    assert "<b>x</b>" not in html and "&lt;b&gt;x&lt;/b&gt;" in html


def test_user_menu_follows_the_language(tmp_path: Path) -> None:
    (tmp_path / "page.html").write_text('{% extends "ui/base.html" %}', encoding="utf-8")

    async def page(request: Request):
        return templates.TemplateResponse(request, "page.html")

    app = Starlette(routes=[Route("/", page)])
    templates = setup(
        app,
        tmp_path,
        app_name="Démo",
        demo=False,
        languages=("fr", "en"),
        current_user=lambda request: _User("lea", "Léa"),
        logout_url="/logout",
    )
    client = TestClient(app)
    client.cookies.set("lang", "en")
    html = client.get("/").text
    assert "Signed in as <strong>Léa</strong>" in html and ">Sign out</a>" in html


def test_demo_page_shows_an_example_user(client: TestClient) -> None:
    assert '<span class="ui-user__name">Léa Martin</span>' in client.get("/_charte").text
