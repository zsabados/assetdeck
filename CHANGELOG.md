# Changelog

English | [Português (Brasil)](CHANGELOG.pt-BR.md)

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.2] - 2026-12-21

### Added
- Details panel: drag the handle under the preview image to make it taller (up to 160 px more, never wider than the panel). Double-click restores the default. The height is saved.

### Changed
- Controls follow one scale: 32 px buttons and fields, 16 px icons, 25 px pills in the top bar. The Favorites and Settings buttons in the sidebar footer, and the back, forward and up buttons, now match it.
- The Settings banner has the same height as the top bar, with the title in a small pill.

### Fixed
- The edge buttons of the asset type filter keep the group border on hover and when checked.
- The checked "Documents" type no longer gets cut off at 1280 px.
- The preview image and the information below it follow the panel width when you narrow the panel.

## [0.2.1] - 2026-12-20

### Changed
- The corner brand block in the top bar is gone; the ASCII art starts at the window edge.
- Settings: the banner shows only the "Settings" title and is shorter; the per-page titles are gone.
- The Favorites button is now a small icon-only button at the bottom of the sidebar, next to Settings. The folder, tag and collection lists get the freed height.
- The details panel can be widened up to 400 px (was 280 px).

### Fixed
- Asset type names in the filter popup and two filter tooltips are translated in English.
- The color dots in the Color filter popup no longer touch the popup edge.

## [0.2.0] - 2026-12-10

### Changed
- New visual style (this replaces the colors and header details of the D1 to D8 steps below where they differ): Inter and JetBrains Mono fonts, blue buttons and active sidebar row with white text, 32 px controls, clearer wording, icon-only brand in the top bar, ASCII art on the top bar, dialog headers and a full-width Settings banner, and the thumbnail size slider moved to the filter row.
- Visual redesign, first step (D1): the accent is now blue (light and dark). Text on blue is dark to keep AA contrast. The active sidebar item stays a grey pill with dark text. Warnings switch from amber to grey. New theme tokens for control border and item, menu and dialog radii (not used on screen yet).
- Visual redesign, controls and focus (D2): buttons, filter pills and fields have a softer border at rest and a stronger one on hover. The keyboard focus ring is blue in both modes. The primary (blue) button uses a dark focus ring, since a blue ring would not show on it.
- Visual redesign, top bar (D3): the top bar is 42 px tall (was 58 px). The brand and the library selector stay centered in it.
- Visual redesign, page header (D4): the navigation line above the grid no longer repeats the library name. It shows only the path ("Toda a biblioteca" at the root, then "Modelos › Cadeiras" in folders). The name stays in the page title, and the full path is in the tooltip.
- Visual redesign, grid header: at the library root, the "Toda a biblioteca" heading above the grid is hidden. The size control stays on the same line. Inside a folder it still shows "Nesta pasta". With no library, the navigation line is empty.
- Visual redesign, sidebar (D5): the group titles (Pastas, Tags, Coleções, Smart Collections) are secondary grey, 11 px, weight 600, and their counters use regular weight. Folder, tag, collection and smart collection rows and the sidebar navigation buttons have a 5 px radius. The selected item stays a grey pill.
- Visual redesign, details panel (D6): the panel is 264 px wide by default (was 244). The labels of the technical sheet sit in a fixed 88 px column, with the values aligned to the right. A saved panel width at the old default (244) moves to the new one on the next start; any other width you chose is kept.
- Visual redesign, property fields (D6, carried over): in the details panel, the property fields have no border at rest and show the border on hover. Their background keeps them visible at rest, in both modes. Keyboard focus draws a 2 px blue border with no change in the field's size.
- Visual redesign, status bar (D7): the bar is 26 px high (was 34). Short messages disappear after 4 seconds. Messages about something still in progress (library check, scan, cover rendering, closing during a scan) and errors that need action stay until the state changes. A short message shown in the meantime does not erase them: the state comes back when the short message ends.
- Visual redesign, details panel: content no longer gets cut at the right edge when property fields are open. Long property names are cut with an ellipsis (the full name is in the tooltip), and the property field moves under its label when it does not fit. This holds at the default width and at the 224 px minimum.
- Visual redesign, menus (D8): context menus, the toolbar filter and category popups and the combo popups have 9 px corners; their items have 5 px corners. The menu corners are still drawn by the theme only, so on a desktop without a compositing manager they may look square.
- Visual redesign, dialogs and unified settings (D9): dialogs use a 12 px bottom corner radius and verb labels on action buttons instead of generic "OK", "Yes" and "No" (including confirmations and input prompts), with Cancel as the safe default for destructive actions. The system color picker and file dialogs are not changed and still show "OK". The Preferences dialog was merged into the Settings window: cover lighting controls now live under Blender and the interface language selector under System, and every change reloads the latest config before saving so nothing is overwritten with stale state.

### Fixed
- Batch rename: pressing Enter renames again when the Rename button is enabled.
- Settings: the language selector shows the language in use when the saved language is empty (it follows the system). Before, it showed Português on an English system.
- The arrows of date and number fields (details panel and settings) are drawn in the theme colors. They were a white block with a dark edge. A number property field no longer forces the panel wider: a very long value is cut at the edge of a narrow panel.
- The window now opens right away even when the library folder is on an unreachable network share. The library check runs in the background; the "library moved" or "not found" dialogs appear over the window once it finishes, and scans only start after the library is confirmed.
- Scanning an empty mount point no longer marks every asset as missing.

## [0.1.2] - 2026-12-02

### Fixed
- The folder picker now lists `/mnt`, `/media` and `/run/media/<user>` in its sidebar on Linux, so NAS shares and disks that mount on demand (fstab `x-systemd.automount`) can be chosen.

## [0.1.1] - 2026-12-02

### Fixed
- Wayland sessions: the app now opens through XWayland (`xcb;wayland`) when both `WAYLAND_DISPLAY` and `DISPLAY` are set, so the window shows up. A user-set `QT_QPA_PLATFORM` still wins.
- An unresponsive network library folder no longer freezes startup; the check waits at most 30 s and shows the usual "not found" dialog.
- Identical previews now share a single file on disk.
- Scanner priority test no longer fails on systems whose session starts at a negative nice value (for example CachyOS).

### Changed
- Updated dependencies: opencv-python-headless 5.1.0.95, numpy 2.5.5, OpenEXR 3.5.5.
- Linux releases now also ship an AppImage.

## [0.1.0] - 2026-10-31

### Added
- Local 2D and 3D digital asset manager for Linux, Windows, and macOS (textures, HDRIs, 3D models, PBR materials, LUTs, IES light profiles, and vectors).
- 100% offline philosophy: no telemetry, no user accounts, and no dependencies on external services or cloud infrastructure.
- File library strictly read-only by default, ensuring original assets are never altered without explicit authorization.
- On-demand background directory scanning and indexing triggered by the user.
- Automatic grouping of PBR material texture maps (`_basecolor`, `_normal`, `_roughness`, etc.) into a single grid card.
- High-quality thumbnail generation and caching, including tonemapping for high-dynamic-range images (`.hdr` and `.exr`).
- Visual duplicate detection using perceptual hashing (identifies similar images across resizes or format conversions).
- Organization system with hierarchical tags (custom colors and aliases), manual collections, filter-based smart collections, favorites, and star ratings.
- Metadata storage in local SQLite database with automatic backup routine and `.json` sidecar mirror alongside each asset for disaster recovery.
- Advanced search with boolean operators (`AND`, `OR`, `NOT`) and combined filters for asset type, file extension, rating, resolution, and dominant color.
- Integrated interactive 3D viewers for HDRIs (360° spherical projection and mirror reflection sphere) and 3D models (`.blend`, `.fbx`, `.obj`) with orbit camera and automatic framing.
- Automatic association of cover/preview images with 3D models via name matching (`Chair.blend` + `Chair.jpg`) and numbered variant support.
- Batch file rename utility with text replacement rules and live on-disk conflict preview.
- Asset relocation feature by dragging cards into folder tree items, moving dependencies (textures and sidecars) with a safety confirmation dialog.
- Local Blender bridge over TCP socket on `127.0.0.1` with secure token authentication:
  - Blender add-on for direct insertion of HDRIs into World, PBR materials with pre-configured node groups, and model linking/appending.
  - Headless model thumbnail and cover rendering executed through the Blender binary.
- Multi-library support with quick switching between library roots in the top toolbar.
- Desktop graphical user interface built with PySide6/Qt featuring native light and dark modes.
