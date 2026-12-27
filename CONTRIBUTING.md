# Submit a Quartzite theme

1. Fork the repository and copy a file in `palettes/`. Use a unique lowercase ID and save the file as `palettes/<id>.json`. IDs use 1–48 ASCII letters, digits, and internal hyphens. The bundled IDs `alpine`, `copper-dusk`, `fern-night`, `midnight-slate`, `paper-lantern`, and `porcelain-teal` are reserved.
2. Keep `version` set to `2` and give your palette a name of up to 60 characters. Supply both `variants.light` and `variants.dark`. Each needs ten editor `colors` and the five `shell` colors `window`, `panel`, `card`, `border`, and `accent`. Use opaque `#RRGGBB` values and keep the file under 16 KiB. Check that editor text and links maintain at least 4.5:1 contrast on the editor and shell surfaces. Accent buttons use white text in light mode and black text in dark mode.
3. Import the file in Quartzite using **Settings → Appearance → Import theme…**. Try both values of **Apply theme to** and switch **Color mode** between Light and Dark. Check notes with links, lists, and code as well as the title bar, settings, and shell controls. Include screenshots of both modes.
4. Add or update the `id`, `name`, `author`, `description`, `format`, and `sha256` fields in `catalog-v2.json`. Set `format` to `2`. Compute SHA-256 from the exact checked-in LF file with `sha256sum palettes/<id>.json` or PowerShell’s `Get-FileHash palettes/<id>.json`.
5. Run `python tools/check_catalog.py` and open a pull request with your screenshots. By submitting, you agree to license the theme under the repository’s GPL-3.0 license.

Maintainers review the palette and its catalog entry together. Apply follows the reviewed file from `main`, so updating a theme requires updating its SHA-256 in the same pull request. GitHub Releases provide downloadable snapshots.
