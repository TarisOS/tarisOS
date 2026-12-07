#!/usr/bin/python3
# Copyright (C) 2026 George Dobreff ("Witcher") and contributors
# SPDX-License-Identifier: GPL-3.0-only

# OpenCode's Taris theme, from the colours of the scheme the shell is showing: the agent's colours
# follow Settings > Colours (blue on a blue scheme, pink on a pink one...). Run by the shell
# (services/AgentTerminal.qml) with the theme's path as its only argument and this JSON on stdin:
# {
#   "light": false,
#   "colours": {"m3surface": "#131313", "m3onSurface": "#ece0d9", ..., "term0": "#353434", ...}
# }
# One mode only, the scheme's: OpenCode uses it for both (a theme with one mode is used for the
# other too). Written atomically, over whatever is there (user-defaults used to leave a link into
# /usr/share, which couldn't be written through).
import json
import os
import sys
import tempfile


def rgb(colour):
    colour = colour.lstrip("#")
    if len(colour) == 3:
        colour = "".join(c * 2 for c in colour)
    return tuple(int(colour[i:i + 2], 16) for i in (0, 2, 4))


def hexed(colour):
    return "#%02x%02x%02x" % colour


def mix(a, b, t):
    ca, cb = rgb(a), rgb(b)
    return hexed(tuple(round(x + (y - x) * t) for x, y in zip(ca, cb)))


def ramp(colour, on_surface, surface):
    # 100 is the lightest step in a dark theme and the darkest in a light one: mixing with the
    # scheme's text and background colours does that on its own
    return {
        "100": mix(colour, on_surface, 0.65),
        "200": mix(colour, on_surface, 0.45),
        "300": mix(colour, on_surface, 0.22),
        "400": colour,
        "500": mix(colour, surface, 0.22),
        "600": mix(colour, surface, 0.42),
        "700": mix(colour, surface, 0.60),
        "800": mix(colour, surface, 0.75),
        "900": mix(colour, surface, 0.88),
    }


def neutral(on_surface, surface):
    return {
        "100": on_surface,
        "200": mix(on_surface, surface, 0.08),
        "300": mix(on_surface, surface, 0.28),
        "400": mix(on_surface, surface, 0.50),
        "500": mix(on_surface, surface, 0.65),
        "600": mix(on_surface, surface, 0.78),
        "700": mix(on_surface, surface, 0.88),
        "800": mix(on_surface, surface, 0.94),
        "900": surface,
    }


def main():
    path = sys.argv[1]
    data = json.load(sys.stdin)
    c = data["colours"]
    light = bool(data.get("light"))

    def get(name, fallback):
        return c.get(name) or fallback

    surface = get("m3surface", "#131313")
    on_surface = get("m3onSurface", "#ece0d9")
    surface_low = get("m3surfaceContainerLow", surface)
    surface_mid = get("m3surfaceContainer", surface_low)
    surface_high = get("m3surfaceContainerHigh", surface_mid)
    on_surface_variant = get("m3onSurfaceVariant", on_surface)
    outline = get("m3outline", on_surface_variant)
    outline_variant = get("m3outlineVariant", outline)
    primary = get("m3primary", on_surface)
    on_primary = get("m3onPrimary", surface)
    primary_container = get("m3primaryContainer", surface_high)
    on_primary_container = get("m3onPrimaryContainer", on_surface)
    secondary = get("m3secondary", primary)
    tertiary = get("m3tertiary", primary)
    error = get("m3error", "#ffb4ab")
    success = get("m3success", "#7fd88f")

    red = get("term1", error)
    green = get("term2", success)
    yellow = get("term3", tertiary)
    # OpenCode's prompt accents (the agent and model line, its border) are its "blue" hue: the
    # scheme's secondary, like the supporting text in Settings, not the terminal's ANSI blue
    blue = secondary
    purple = get("term5", secondary)
    cyan = get("term6", "#56b6c2")
    orange = tertiary

    added = green
    removed = red

    base = {
        "categorical": ["blue", "purple", "green", "orange", "red"],
        "text": {
            "base": on_surface,
            "muted": on_surface_variant,
            "faint": mix(on_surface_variant, surface, 0.35),
            "action": {
                "primary": {
                    "base": on_surface,
                    "$disabled": outline,
                    "$focused": surface,
                    "$selected": primary,
                },
                "secondary": {
                    "base": on_surface_variant,
                    "$hovered": on_surface,
                },
                "destructive": {
                    "base": on_primary,
                    "$disabled": outline,
                },
            },
            "formfield": {
                "base": on_surface,
                "$hovered": primary,
                "$focused": primary,
                "$pressed": primary,
                "$disabled": outline,
                "$selected": primary,
            },
            "feedback": {
                "error": {"base": error},
                "warning": {"base": tertiary},
                "success": {"base": success},
                "info": {"base": primary},
            },
        },
        "background": {
            "base": surface,
            "raised": {
                "base": surface_low,
                "high": surface_mid,
                "max": surface_high,
            },
            "action": {
                "primary": {
                    "base": "transparent",
                    "$hovered": surface_high,
                    "$focused": primary_container,
                    "$selected": "transparent",
                },
                "secondary": {"base": "transparent"},
                "destructive": {"base": error},
            },
            "formfield": {"base": surface},
            "feedback": {
                "error": {"base": surface},
                "warning": {"base": surface},
                "success": {"base": surface},
                "info": {"base": surface},
            },
        },
        "border": {"base": outline_variant},
        "scrollbar": {"base": outline},
        "diff": {
            "text": {
                "added": added,
                "removed": removed,
                "context": on_surface_variant,
                "hunkHeader": on_surface_variant,
            },
            "background": {
                "added": mix(surface, added, 0.16),
                "removed": mix(surface, removed, 0.16),
                "context": surface_low,
            },
            "highlight": {
                "added": added,
                "removed": removed,
            },
            "lineNumber": {
                "text": outline,
                "background": {
                    "added": mix(surface, added, 0.10),
                    "removed": mix(surface, removed, 0.10),
                },
            },
        },
        "syntax": {
            "comment": on_surface_variant,
            "keyword": primary,
            "function": secondary,
            "variable": red,
            "string": green,
            "number": tertiary,
            "type": yellow,
            "operator": cyan,
            "punctuation": on_surface,
        },
        "markdown": {
            "text": on_surface,
            "heading": primary,
            "link": secondary,
            "linkText": cyan,
            "code": green,
            "blockQuote": tertiary,
            "emphasis": tertiary,
            "strong": primary,
            "horizontalRule": outline,
            "listItem": secondary,
            "listEnumeration": cyan,
            "image": secondary,
            "imageText": cyan,
            "codeBlock": on_surface,
        },
        "@dialog": {
            "background": {
                "base": surface_low,
                "action": {
                    "primary": {"$hovered": surface_mid},
                },
            },
        },
    }

    hues = {
        "gray": neutral(on_surface, surface),
        "neutral": neutral(on_surface, surface),
        "red": ramp(red, on_surface, surface),
        "orange": ramp(orange, on_surface, surface),
        "yellow": ramp(yellow, on_surface, surface),
        "green": ramp(green, on_surface, surface),
        "cyan": ramp(cyan, on_surface, surface),
        "blue": ramp(blue, on_surface, surface),
        "purple": ramp(purple, on_surface, surface),
        "accent": ramp(primary, on_surface, surface),
        "interactive": ramp(secondary, on_surface, surface),
    }

    theme = {
        "$schema": "https://opencode.ai/theme.json",
        "base": base,
        "light" if light else "dark": {"hue": hues},
    }

    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".taris-theme.", suffix=".json")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(theme, f, indent=2)
            f.write("\n")
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


if __name__ == "__main__":
    main()
