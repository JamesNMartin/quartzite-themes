"""Check the public catalog, theme schema, and exact bytes Quartzite downloads."""

import hashlib
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROLES = {
    "background", "text", "muted", "heading", "link", "marker",
    "codeBackground", "keyword", "string", "number",
}
SHELL_ROLES = {"window", "panel", "card", "border", "accent"}
RESERVED = {"alpine", "copper-dusk", "fern-night", "midnight-slate", "paper-lantern", "porcelain-teal"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(data):
    def unique_object(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), "Repeated JSON property")
        return result

    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object)


def label(value, limit):
    return (isinstance(value, str) and value == value.strip()
            and 1 <= len(value.encode("utf-16-le")) // 2 <= limit
            and not any(unicodedata.category(c) in {"Cc", "Cf", "Zl", "Zp"} for c in value))


def luminance(value):
    def linear(channel):
        channel /= 255
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4

    return sum(weight * linear(int(value[start:start + 2], 16))
               for weight, start in ((0.2126, 1), (0.7152, 3), (0.0722, 5)))


def check_colors(colors, roles, label):
    require(set(colors) == roles and all(re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in colors.values()),
            f"{label}: expected opaque #RRGGBB values for all palette colors")


def contrast(ground, foreground):
    dark, light = sorted((luminance(ground), luminance(foreground)))
    return (light + 0.05) / (dark + 0.05)


def check_editor(colors, label):
    check_colors(colors, ROLES, label)
    for ground, roles in (
        ("background", ("text", "muted", "heading", "link", "marker")),
        ("codeBackground", ("text", "muted", "heading", "link", "keyword", "string", "number")),
    ):
        for role in roles:
            require(contrast(colors[ground], colors[role]) >= 4.5, f"{label}: {role} needs 4.5:1 contrast on {ground}")


def check_variant(variant, mode, label):
    require(set(variant) == {"colors", "shell"}, f"{label}: expected editor and app colors")
    colors, shell = variant["colors"], variant["shell"]
    check_editor(colors, label)
    check_colors(shell, SHELL_ROLES, label)
    dark = mode == "dark"
    for surface in (colors["background"], colors["codeBackground"], shell["window"], shell["panel"], shell["card"]):
        for role in ("text", "muted", "link"):
            color = colors[role]
            require(contrast(surface, color) >= 4.5 and (luminance(color) > luminance(surface)) == dark,
                    f"{label}: {role} needs 4.5:1 contrast on {surface} and must suit the {mode} mode")
    require(contrast(shell["accent"], "#000000" if dark else "#FFFFFF") >= 4.5,
            f"{label}: accent buttons need 4.5:1 text contrast")


def validate_catalog(filename, version):
    catalog_data = (ROOT / filename).read_bytes()
    require(len(catalog_data) <= 256 * 1024, "Catalog exceeds 256 KiB")
    catalog = read_json(catalog_data)
    require(set(catalog) == {"version", "themes"} and type(catalog["version"]) is int and catalog["version"] == version,
            f"{filename}: expected catalog version {version}")
    require(isinstance(catalog["themes"], list) and len(catalog["themes"]) <= 200, "Catalog allows up to 200 themes")
    seen = set()
    files = set()
    for entry in catalog["themes"]:
        fields = {"id", "name", "author", "description", "sha256"}
        if version == 2:
            fields.add("format")
        require(set(entry) == fields, f"{filename}: unexpected catalog fields")
        theme_format = entry.get("format", 1)
        require(type(theme_format) is int and theme_format in {1, 2}, "Expected theme format 1 or 2")
        item = entry["id"]
        require(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?", item)
                and item not in RESERVED and item not in seen, f"Invalid, duplicated, or reserved theme ID: {item}")
        seen.add(item)
        for key, limit in (("name", 60), ("author", 60), ("description", 240)):
            require(label(entry[key], limit), f"{item}: invalid catalog {key}")
        theme_path = ROOT / ("themes" if theme_format == 1 else "palettes") / f"{item}.json"
        files.add(theme_path)
        data = theme_path.read_bytes()
        require(0 < len(data) <= 16 * 1024 and b"\r" not in data, f"{item}: use LF and stay under 16 KiB")
        require(hashlib.sha256(data).hexdigest() == entry["sha256"].lower(), f"{item}: SHA-256 mismatch")
        theme = read_json(data)
        palette_key = "colors" if theme_format == 1 else "variants"
        require(set(theme) == {"version", "id", "name", palette_key} and type(theme["version"]) is int
                and theme["version"] == theme_format, f"{item}: expected theme format {theme_format}")
        require(theme["id"] == item and theme["name"] == entry["name"], f"{item}: catalog ID or name mismatch")
        if theme_format == 1:
            check_editor(theme["colors"], item)
        else:
            variants = theme["variants"]
            require(set(variants) == {"light", "dark"}, f"{item}: both light and dark variants are required")
            for mode, variant in variants.items():
                check_variant(variant, mode, f"{item} ({mode})")
    print(f"Validated {len(seen)} Quartzite themes in {filename}")
    return files


if __name__ == "__main__":
    referenced = validate_catalog("catalog.json", 1) | validate_catalog("catalog-v2.json", 2)
    available = set((ROOT / "themes").glob("*.json")) | set((ROOT / "palettes").glob("*.json"))
    require(referenced == available, "Catalogs and theme files differ")
