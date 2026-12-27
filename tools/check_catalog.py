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


def validate():
    catalog_data = (ROOT / "catalog.json").read_bytes()
    require(len(catalog_data) <= 256 * 1024, "Catalog exceeds 256 KiB")
    catalog = read_json(catalog_data)
    require(set(catalog) == {"version", "themes"} and type(catalog["version"]) is int and catalog["version"] == 1,
            "Expected catalog version 1")
    require(isinstance(catalog["themes"], list) and len(catalog["themes"]) <= 200, "Catalog allows up to 200 themes")
    seen = set()
    for entry in catalog["themes"]:
        require(set(entry) == {"id", "name", "author", "description", "sha256"}, "Unexpected catalog fields")
        item = entry["id"]
        require(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?", item)
                and item not in RESERVED and item not in seen, f"Invalid, duplicated, or reserved theme ID: {item}")
        seen.add(item)
        for key, limit in (("name", 60), ("author", 60), ("description", 240)):
            require(label(entry[key], limit), f"{item}: invalid catalog {key}")
        data = (ROOT / "themes" / f"{item}.json").read_bytes()
        require(0 < len(data) <= 16 * 1024 and b"\r" not in data, f"{item}: use LF and stay under 16 KiB")
        require(hashlib.sha256(data).hexdigest() == entry["sha256"].lower(), f"{item}: SHA-256 mismatch")
        theme = read_json(data)
        require(set(theme) == {"version", "id", "name", "colors"} and type(theme["version"]) is int and theme["version"] == 1,
                f"{item}: expected a version 1 editor palette")
        require(theme["id"] == item and theme["name"] == entry["name"], f"{item}: catalog ID or name mismatch")
        colors = theme["colors"]
        require(set(colors) == ROLES and all(re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in colors.values()),
                f"{item}: expected ten opaque #RRGGBB colors")
        for ground, roles in (
            ("background", ("text", "muted", "heading", "link", "marker")),
            ("codeBackground", ("text", "muted", "heading", "link", "keyword", "string", "number")),
        ):
            for role in roles:
                dark, light = sorted((luminance(colors[ground]), luminance(colors[role])))
                require((light + 0.05) / (dark + 0.05) >= 4.5, f"{item}: {role} needs 4.5:1 contrast on {ground}")
    require(seen == {file.stem for file in (ROOT / "themes").glob("*.json")}, "Catalog and theme files differ")
    print(f"Validated {len(seen)} Quartzite themes")


if __name__ == "__main__":
    validate()
