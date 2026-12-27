# Submit a Quartzite theme

1. Fork the repository and copy an existing file in `themes/`. Use a unique lowercase ID and save the file as `themes/<id>.json`. IDs use 1–48 ASCII letters, digits, and internal hyphens. The bundled IDs `alpine`, `copper-dusk`, `fern-night`, `midnight-slate`, `paper-lantern`, and `porcelain-teal` are reserved.
2. Set `version` to `1` and give your palette a name of up to 60 characters. Keep all ten `colors` roles and use `#RRGGBB` values. Keep the JSON under 16 KiB. Submissions are editor palettes.
3. Import the file in Quartzite using **Settings → Appearance → Import theme…**. Check Source mode and Live Preview on a note with links, lists, and both inline and fenced code. Capture light or dark screenshots, as applicable.
4. Add or update the `id`, `name`, `author`, `description`, and `sha256` fields in `catalog.json`. For `sha256`, use the exact bytes of the checked-in LF JSON file. Compute it with `sha256sum themes/<id>.json` or PowerShell’s `Get-FileHash themes/<id>.json`.
5. Run `python tools/check_catalog.py` and open a pull request with your screenshots. By submitting, you agree to license the theme under the repository’s GPL-3.0 license.

Maintainers review the palette and its catalog entry together. Apply follows the reviewed file from `main`, so updating a theme requires updating its SHA-256 in the same pull request. GitHub Releases provide downloadable snapshots.
