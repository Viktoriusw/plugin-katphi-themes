"""
Temas desde el asistente y el control por voz: «modo oscuro», «modo claro»,
«alto contraste», «pon el tema Vampire».

El tema de alto contraste (negro, amarillo y blanco, letra grande) se crea la
primera vez que se pide, como tema personalizado.
"""
from __future__ import annotations

import unicodedata

from themes_i18n import tr

HIGH_CONTRAST_ID = "high_contrast"

HIGH_CONTRAST = {
    "name": "Alto contraste",
    "description": "Negro, amarillo y blanco con letra grande (accesibilidad)",
    "version": "1.0.0",
    "colors": {
        "primary": "#FFFFFF", "secondary": "#FFFF00", "background": "#000000", "surface": "#000000",
        "accent": "#FFFF00", "success": "#00FF00", "warning": "#FFFF00", "error": "#FF6060",
        "border": "#FFFFFF", "hover": "#333300", "selected": "#0000AA",
        "button_background": "#000000", "button_border": "#FFFF00", "button_hover": "#333300",
        "button_pressed": "#666600", "toolbar_background": "#000000", "toolbar_border": "#FFFFFF",
        "input_background": "#000000", "input_border": "#FFFFFF", "input_focus": "#FFFF00",
        "tab_background": "#000000", "tab_selected": "#0000AA", "tab_hover": "#333300",
        "login_button": "#FFFF00", "login_button_hover": "#FFFFFF", "login_button_pressed": "#CCCC00",
        "logout_button": "#FF6060", "logout_button_hover": "#FF9090", "logout_button_pressed": "#CC3030",
        "status_success": "#00FF00", "panel_background": "#000000", "panel_header": "#000000",
        "card_background": "#000000", "card_border": "#FFFFFF", "icon_color": "#FFFF00",
        "icon_button_background": "transparent", "icon_button_hover": "#333300", "glow_accent": "#FFFF00",
        "navbar_button_background": "transparent", "navbar_button_hover": "#333300",
        "navbar_button_pressed": "#666600", "navbar_button_text": "#FFFFFF",
    },
    "fonts": {"family": "Segoe UI, Arial, sans-serif", "size_small": "11pt", "size_normal": "13pt",
              "size_large": "15pt", "size_title": "18pt"},
    "spacing": {"xs": "3px", "sm": "6px", "md": "10px", "lg": "14px", "xl": "18px"},
    "borders": {"radius": "2px", "width": "2px"},
    "effects": {"glow": False, "neon": False, "scan_lines": False, "glow_intensity": 0,
                "hover_brightness": 0},
}

PROMPT = """Themes plugin (look of the browser interface):
- <theme>dark</theme>, <theme>light</theme> switch between dark and light mode.
- <theme>contrast</theme> applies the high-contrast theme (black, yellow and white, large text) for low vision.
- <theme>list</theme> lists the installed themes; <theme>set NAME</theme> applies one of them."""

DIRECT = [
    (r"(?:pon|activa|cambia a|usa)(?: el)? (?:modo|tema) oscuro|modo oscuro|modo noche", "dark"),
    (r"(?:pon|activa|cambia a|usa)(?: el)? (?:modo|tema) claro|modo claro|modo dia", "light"),
    (r"(?:pon|activa|cambia a|usa)(?: el)?(?: modo| tema)? (?:de )?alto contraste|alto contraste", "contrast"),
    (r"(?:que|cuales) temas (?:hay|tengo)|lista(?: de)? temas|(?:dime|lee)(?: los)? temas", "list"),
    (r"(?:pon|activa|cambia a|usa) el tema (.+)", "set {}"),
]


def _plain(text):
    text = unicodedata.normalize("NFD", (text or "").lower())
    return "".join(c for c in text if unicodedata.category(c) != "Mn").strip(" .,:;!?¿¡\"'")


class ThemeTools:
    def __init__(self, plugin):
        self.plugin = plugin

    @property
    def engine(self):
        return self.plugin.theme_engine

    def spec(self):
        return {"tag": "theme", "name": tr("Temas"), "prompt": PROMPT, "run": self.run,
                "direct": DIRECT, "direct_llm": False}

    def _apply(self, theme_id, done, label):
        if self.engine.apply_theme(theme_id):
            done(True, tr("Tema «{name}» aplicado.", name=label), "")
        else:
            done(False, tr("No se pudo aplicar el tema «{name}».", name=label), "")

    def run(self, arg, done):
        verb, _, rest = (arg or "").strip().partition(" ")
        verb = verb.lower()
        if self.engine is None:
            done(False, tr("El motor de temas no está disponible."), "")
        elif verb in ("dark", "light"):
            self._apply(verb, done, tr("oscuro") if verb == "dark" else tr("claro"))
        elif verb == "contrast":
            if HIGH_CONTRAST_ID not in self.engine.themes:
                data = dict(HIGH_CONTRAST, name=tr("Alto contraste"))
                if not self.engine.create_custom_theme(HIGH_CONTRAST_ID, data):
                    done(False, tr("No se pudo crear el tema de alto contraste."), "")
                    return
            self._apply(HIGH_CONTRAST_ID, done, tr("Alto contraste"))
        elif verb == "list":
            names = [t["name"] for t in self.engine.get_available_themes()]
            done(True, tr("Temas instalados: {names}.", names=", ".join(names)),
                 "[Themes] Installed: " + ", ".join(names))
        elif verb == "set" and rest.strip():
            wanted = _plain(rest)
            for t in self.engine.get_available_themes():
                if wanted in (_plain(t["id"]), _plain(t["name"])) or _plain(t["name"]).startswith(wanted):
                    self._apply(t["id"], done, t["name"])
                    return
            done(False, tr("No encuentro el tema «{name}».", name=rest.strip()),
                 "[Themes] Unknown theme. Use <theme>list</theme>.")
        else:
            done(False, tr("Orden no válida para los temas: {arg}", arg=arg),
                 "[Browser] Unknown <theme> command. Use dark, light, contrast, list or set NAME.")
