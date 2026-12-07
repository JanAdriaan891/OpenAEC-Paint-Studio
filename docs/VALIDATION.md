# Validation — 2026.44.0 Rust migration

The Rust implementation replaces the React/Tauri editor, TypeScript image logic and Node API/MCP. Owned crates are paint-core, paint-services, openaec-paint-studio and paint-tools. UI provenance is pinned in vendor/BLUEPRINT-REVISION.

## Automated checks

`cargo test --workspace --locked`: **28 tests passed** in the migration workspace:

- 15 image/document integration tests: existing JSON compatibility, PNG alpha and image opacity, brush dots, fill/eraser, selection/history, vector geometry/SVG, crop/fill interaction, corrections, PNG/JPEG/WebP imports/exports, IFCX/IFCXB pixel/alpha roundtrips and invalid metadata/dimension rejection. Independent fixtures cover TIFF, PSD, AVIF, HEIC, JPEG XL and JPEG 2000; a generated Bayer DNG exercises real RAW development.
- 2 adaptive ribbon policy tests.
- 6 native UI tests: real tiny-skia screen rendering in three themes and multiple widths, measured control bounds from 560–1920 px, collapsed group command access, Escape behavior, zoom/pan without document edits and retaining invalid text drafts for correction.
- 4 API/MCP/store tests: actual local HTTP authentication/origin/Host checks, document revisions, MCP-driven drawing and PNG export, persistence across restarts, remote URL rejection and a spawned MCP stdio process with protocol-only stdout.
- 1 Ed25519 signing test rejects changed artifact bytes and a wrong trusted public key. The Rust verifier also successfully verifies a previous Node-signed installer against the existing repository key.

Formatting is checked for all owned Rust crates. Vendored Blueprint sources are unchanged. Current README screenshots come from the real Rust renderer, rather than an HTML mockup.

## Distribution checks

The build workflow compiles Linux x64, Windows x64, universal Intel/Apple Silicon macOS and browser Wasm. Native process smoke checks render a PNG through each platform's built API. Linux also launches the desktop executable under Xvfb. Windows checks a silent NSIS installation and its Open With registration. macOS checks both architectures, ad-hoc codesigning and DMG integrity. Complete corresponding source includes locked Cargo dependencies and offline configuration.

The Playwright smoke test exercises real Rust/Wasm drawing, undo/redo, Escape, Ctrl+A without DOM text selection, Ctrl+wheel zoom, middle-button pan, editable text, IndexedDB draft recovery, narrow ribbon layout and image-only open filtering, and actual TIFF/PSD/HEIC/AVIF/JXL/JP2/DNG imports. Browser tests run in isolated profiles and do not change the user's existing draft.

A source archive and successful compilation cannot verify every operating-system interaction. Finder's native openFiles bridge and graphical behavior on physical Windows/macOS machines still benefit from normal platform acceptance testing. No Authenticode or Apple Developer ID/notarization certificate is configured; detached release signatures are independent Ed25519 signatures.

## Compatibility and limits

The API v1 document schema and six MCP tool names remain compatible with 2026.43.1. IFCX/IFCXB save a PNG raster, not editable scene operations. Browser IndexedDB retains the previous draft schema. Native Rust drafts use their own platform data location; old Tauri application data is retained by upgrades.

Imports have bounded size/dimensions and depend on the decoder's supported profiles/camera models. First frame/page only; PSD layers are flattened; no dedicated color-management or RAW adjustment workflow. See IMAGE-FORMATS.md and IFCX.md.

## 2026.45.0 workflow changes — 2 November 2026

The core document and API schema stay at v1. Save now writes a portable editable `*.paint.json` envelope; IFCX/IFCXB remain raster exchange. The new tests cover project roundtrips and invalid versions; original/result import dimensions; cancellation and dirty-state integrity; atomic native file replacement; browser download cancellation; screenshot paste, expansion and undo; transparent PNG clipboard; actual browser text copy/paste through a Rust clipboard adapter; rectangular pixel editing and cached previews; transformed subset alignment in six directions; and late/recovered draft handling.

The workspace suite has 41 tests: 14 UI/state, 2 ribbon, 15 original core, 5 new core workflows, 4 services and 1 signing. Browser checks exercise the actual Rust/Wasm editor in isolated profiles. The new workflow suite also checks keyboard access to pixel mode, moves pixels, restores vectors with Undo, reopens a downloaded project and checks draft recovery at 560 px. Browser offline cold start and warm reload both fail without a server; no PWA offline support is claimed.

The release-mode benchmark executes five isolated samples per input size and publishes its [raw measurements and report](benchmarks/2026-11-02.md). It measures our core, not human usability or competitor speed. Physical Windows/macOS and cross-application native clipboard acceptance remain separate from CI compilation/packaging.

## Decoder hardening — 16 November 2026

The locked `image 0.25.10` source is vendored with two small, documented patches;
no unrelated dependency versions change. The WebP adapter forwards the memory
limit before EXIF/ICC/XMP reads and returns `ImageError::Limits`. BMP files whose
pixel offset overlaps headers, masks or the declared palette are rejected rather
than silently displaying metadata as pixels. Truncated/overstated palettes are
also rejected; embedded V4/V5 masks and headerless ICO/DIB paths stay supported.
See [patch provenance and remaining scope](../vendor/image/PAINT-CHANGES.md).

Six decoder regression tests cover the 64-byte WebP reproducer (including a wrong
filename extension), its valid control, three metadata readers, dimension checks,
WebP alpha/EXIF rotation, six BMP header/palette/mask variants with normal offsets
and gaps, overlapping offsets and ICO. The native test binary exits before any
single allocation above 320 MB, so reverting the WebP fix cannot reserve the
reported 4 GiB on the test host. An app-state test checks failed imports preserve
editable objects, selection, dirty state, undo/redo and subsequent project saving.

The browser workflow suite opens both malformed files in an isolated profile,
checks the editable draft is unchanged, continues the save/edit workflow and
independently reads back the red/blue pixels of valid BMP/ICO imports. It also
opens the valid WebP control. These automated checks do not close the remaining
physical-platform and human-task acceptance in issue #7.

## Workflow measurements and MCP alpha — 7 December 2026

PR #9's decoder repairs are merged into main. MCP document creation now accepts
an optional `background` (`transparent` or a valid hex color), preserving white
when omitted. The four release-mode service integration tests pass, including
real transparent PNG output, default/explicit colors and invalid input rejection.
The seven-platform workflow passes with 48 workspace tests and both browser
suites for this Rust implementation.

The [dated report and raw data](benchmarks/2026-12-07.md) preserve 15 isolated
native stress samples and 40 automation roundtrips across Paint REST/MCP,
JS Paint and Photopea. Independent Pillow validation accepts 30 full annotations;
10 Photopea reference-script annotations fail the visible-label check and receive
no annotation timing. The partial benchmark correctly exits nonzero. This is
separate from the green application regression tests and is not a Photopea bug
claim. Physical native acceptance and first-time-user tests in #7 remain open.

Browser project-reopen acceptance waits for the download dialog to detach and
two animation frames to process the Rust save completion before the next chord.
File-picker chords stay held for 50 ms so modifier down/up events span an iced
frame. This avoids a test race with download/focus completion without retrying
failed assertions or relaxing document/clipboard checks.
