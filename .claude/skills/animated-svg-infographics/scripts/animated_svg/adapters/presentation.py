"""Shared output formatting and restrained theme tokens."""
import json
from html import escape

THEMES = {
    "light": {"background": "#f7f9fd", "surface": "#ffffff", "ink": "#17253e",
              "muted": "#53637b", "line": "#7c8da7", "border": "#cbd5e4",
              "accent": "#2856cf", "soft": "#e8eefc"},
    "dark": {"background": "#101727", "surface": "#1b263b", "ink": "#f2f5fc",
             "muted": "#b9c5dc", "line": "#8c9bb7", "border": "#3b4b66",
             "accent": "#a6c5ff", "soft": "#2a3c60"},
    "blueprint": {"background": "#0e2943", "surface": "#163955", "ink": "#f0f7ff",
                  "muted": "#bbd6e9", "line": "#81b2d0", "border": "#477694",
                  "accent": "#86e1eb", "soft": "#244f67"},
}

_TRANSLATIONS = {
    "en": {
        "diagram": "Animated diagram", "controls": "Playback controls",
        "timeline": "Timeline", "timelineAria": "Timeline, seconds",
        "play": "Play", "pause": "Pause", "overview": "Overview",
        "nextStep": "Next step", "nextStepAria": "Show next explanation stage",
        "previousStep": "Previous step", "previousStepAria": "Show previous explanation stage",
        "chapterStatus": "Step {index} of {total}: {title}",
        "chapterNames": {"elements": "Elements", "connections": "Connections",
                         "flow": "Flow", "overview": "Overview"},
        "playFromStart": "Play animation from beginning", "playAnimation": "Play animation",
        "pauseAnimation": "Pause animation", "complete": "Complete overview",
        "paused": "Paused", "playing": "Playing",
        "reducedMotion": "Reduced motion: use the timeline or overview.",
        "timeAria": "{time} of {duration} seconds",
        "invalidTime": "Timeline time must be a finite number of seconds",
        "provenance": "Content status and sources",
        "provenanceNote": "These references come from the brief. Source support and factual accuracy require a separate review.",
        "noSources": "No external sources were supplied.",
        "noScript": "The complete diagram is visible. Playback requires JavaScript.",
        "infographic": "SVG INFOGRAPHIC",
        "layouts": {"process": "PROCESS", "architecture": "ARCHITECTURE", "comparison": "COMPARISON"},
        "evidence": {"illustrative": "Illustrative", "user-provided": "User-provided",
                     "sourced": "Source references supplied"},
    },
    "pl": {
        "diagram": "Animowany diagram", "controls": "Sterowanie odtwarzaniem",
        "timeline": "Oś czasu", "timelineAria": "Oś czasu w sekundach",
        "play": "Odtwórz", "pause": "Wstrzymaj", "overview": "Widok całości",
        "nextStep": "Następny krok", "nextStepAria": "Pokaż kolejny etap wyjaśnienia",
        "previousStep": "Poprzedni krok", "previousStepAria": "Pokaż poprzedni etap wyjaśnienia",
        "chapterStatus": "Krok {index} z {total}: {title}",
        "chapterNames": {"elements": "Elementy", "connections": "Połączenia",
                         "flow": "Przepływ", "overview": "Całość"},
        "playFromStart": "Odtwórz animację od początku", "playAnimation": "Odtwórz animację",
        "pauseAnimation": "Wstrzymaj animację", "complete": "Pełny widok",
        "paused": "Wstrzymano", "playing": "Odtwarzanie",
        "reducedMotion": "Ograniczony ruch: użyj osi czasu lub widoku całości.",
        "timeAria": "{time} z {duration} sekund",
        "invalidTime": "Czas animacji musi być skończoną liczbą sekund",
        "provenance": "Treść i źródła",
        "provenanceNote": "Źródła pochodzą z opisu wejściowego. Ich zgodność z treścią i poprawność faktów wymagają osobnego sprawdzenia.",
        "noSources": "Nie podano źródeł zewnętrznych.",
        "noScript": "Cały diagram jest widoczny. Odtwarzanie wymaga obsługi JavaScript.",
        "infographic": "INFOGRAFIKA SVG",
        "layouts": {"process": "PROCES", "architecture": "ARCHITEKTURA", "comparison": "PORÓWNANIE"},
        "evidence": {"illustrative": "Przykład ilustracyjny", "user-provided": "Podane przez użytkownika",
                     "sourced": "Podano odniesienia do źródeł"},
    },
}


def translations(language):
    """One language catalog serves HTML markup, SVG labels, and player messages."""
    return _TRANSLATIONS[language]


def seconds(value, language):
    rendered = f"{value:.1f}"
    return rendered.replace(".", ",") if language == "pl" else rendered


def number(value):
    """Stable, concise decimal coordinates without locale dependence."""
    return f"{value:.4f}".rstrip("0").rstrip(".") or "0"


def text(value):
    return escape(str(value), quote=True)


def script_json(value):
    """JSON safe in an HTML script data block, including hostile brief text."""
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":"))
            .replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def theme_variables(theme):
    return ";".join(f"--{key}:{value}" for key, value in THEMES[theme].items())
