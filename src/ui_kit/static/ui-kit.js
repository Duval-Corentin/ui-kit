// ui-kit : petits comportements, sans dépendance. Chargé dans le <head>.
// - Thème (auto, clair, sombre) : appliqué avant l'affichage pour éviter un éclair de
//   l'autre thème, puis boutons [data-ui-theme] (macro theme_switch). Choix gardé dans
//   localStorage sous la clé « theme ».
// - Taille du texte (normal, large, xlarge) : <html data-text-size>, appliquée avant l'affichage,
//   boutons [data-ui-text-size] du menu Réglages, choix gardé sous la clé « text_size ».
// - Langue : boutons [data-ui-lang] ; pose le cookie « lang » (un an) et recharge la page, que le
//   serveur rend dans cette langue.
// - Menus <details class="ui-menu"> : fermés par un clic à l'extérieur ou la touche Échap.
(function () {
  var racine = document.documentElement;

  function lireTheme() {
    try {
      var t = localStorage.getItem("theme");
      return t === "light" || t === "dark" ? t : "auto";
    } catch (e) {
      return "auto";
    }
  }

  function appliquerTheme(theme) {
    if (theme === "light" || theme === "dark") racine.dataset.theme = theme;
    else delete racine.dataset.theme;
    document.querySelectorAll("[data-ui-theme]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.uiTheme === theme));
    });
  }

  function choisirTheme(theme) {
    try {
      if (theme === "auto") localStorage.removeItem("theme");
      else localStorage.setItem("theme", theme);
    } catch (e) {}
    appliquerTheme(theme);
  }

  var TAILLES = ["normal", "large", "xlarge"];

  function lireTaille() {
    try {
      var t = localStorage.getItem("text_size");
      return TAILLES.indexOf(t) > 0 ? t : "normal";
    } catch (e) {
      return "normal";
    }
  }

  function appliquerTaille(taille) {
    if (taille === "normal") delete racine.dataset.textSize;
    else racine.dataset.textSize = taille;
    document.querySelectorAll("[data-ui-text-size]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.uiTextSize === taille));
    });
  }

  function choisirTaille(taille) {
    try {
      if (taille === "normal") localStorage.removeItem("text_size");
      else localStorage.setItem("text_size", taille);
    } catch (e) {}
    appliquerTaille(taille);
  }

  function choisirLangue(langue) {
    document.cookie = "lang=" + encodeURIComponent(langue) + "; path=/; max-age=31536000; SameSite=Lax";
    location.reload();
  }

  function fermerMenus(sauf) {
    document.querySelectorAll("details.ui-menu[open]").forEach(function (m) {
      if (m !== sauf) m.removeAttribute("open");
    });
  }

  function basculerNav(ouvert) {
    var nav = document.getElementById("ui-nav");
    var bouton = document.querySelector(".ui-nav-toggle");
    if (!nav || !bouton) return;
    nav.dataset.uiOpen = String(ouvert);
    bouton.setAttribute("aria-expanded", String(ouvert));
  }

  appliquerTheme(lireTheme());
  appliquerTaille(lireTaille());

  document.addEventListener("DOMContentLoaded", function () {
    appliquerTheme(lireTheme());
    var nav = document.getElementById("ui-nav");
    var bouton = document.querySelector(".ui-nav-toggle");
    if (nav && bouton && nav.querySelector("a")) {
      nav.dataset.uiCollapsible = "true";
      basculerNav(false);
      bouton.hidden = false;
    }
    appliquerTaille(lireTaille());
  });

  document.addEventListener("click", function (ev) {
    var bouton = ev.target.closest("[data-ui-theme]");
    if (bouton) choisirTheme(bouton.dataset.uiTheme);
    var toggle = ev.target.closest(".ui-nav-toggle");
    if (toggle) {
      basculerNav(toggle.getAttribute("aria-expanded") !== "true");
    } else if (!ev.target.closest(".ui-header") || ev.target.closest(".ui-nav a")) {
      basculerNav(false);
    }
    var taille = ev.target.closest("[data-ui-text-size]");
    if (taille) choisirTaille(taille.dataset.uiTextSize);
    var langue = ev.target.closest("[data-ui-lang]");
    if (langue && langue.getAttribute("aria-pressed") !== "true") choisirLangue(langue.dataset.uiLang);
    fermerMenus(ev.target.closest("details.ui-menu"));
  });

  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape") return;
    var nav = document.getElementById("ui-nav");
    if (nav && nav.dataset.uiOpen === "true") {
      basculerNav(false);
      var toggle = document.querySelector(".ui-nav-toggle");
      if (toggle) toggle.focus();
    }
    var ouvert = document.querySelector("details.ui-menu[open]");
    if (!ouvert) return;
    fermerMenus(null);
    var resume = ouvert.querySelector("summary");
    if (resume) resume.focus();
  });
})();
