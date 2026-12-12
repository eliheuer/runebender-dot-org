---
title: "Architecture"
lede: "A Rust workspace with a reusable font engine and a shared browser view tree."
status: "Alpha"
stability: "Verify file paths against the current source"
order: 26
description: "The Runebender source map and ownership boundaries."
---

Runebender's root `runebender` Cargo package builds the native editor, headless commands, and a library that re-exports the font engine.
The separate `web/` Cargo workspace reuses the application view tree with an in-memory browser host.
The host presents the shared scene through WebGPU, then WebGL2, with a CPU renderer using Canvas2D as the final fallback.
A renderer switch preserves the open project, selection, and undo history.
The host forwards accessibility actions to the shared widgets and sends font preview and TTF compilation to browser workers.
Sibling repositories are independent projects.

## Source map

| Path | Responsibility |
| --- | --- |
| `crates/runebender_core/src/lib.rs` | Font-engine module root. |
| `crates/runebender_editor/src/` | Headless sessions, commands, tools, and canvas scene. |
| `src/main.rs` | Executable composition root. |
| `crates/runebender_core/src/font/` | Canonical `Project`, source operations, history, persistence, interpolation, and compilation. |
| `crates/runebender_core/src/outline/`, `crates/runebender_core/src/text/`, `crates/runebender_core/src/analysis/` | Reusable geometry, shaping, and measurement. |
| `crates/runebender_core/src/formats/` | Source-format adapters and persistent metadata. |
| `crates/runebender_core/src/automation/` | Agent and live-editor operation contracts. |
| `crates/runebender_core/src/workflows/`, `crates/runebender_core/src/ui/` | Saved workflows and toolkit-independent editor data. |
| `src/application/controller/` | User intent, commands, sessions, and tools. |
| `src/application/views/` | Xilem views, panels, and canvas. |
| `src/application/design/` | Theme palette, design tokens, control states, and recipes. |
| `src/application/services/` | Files, dialogs, watching, live IPC, and screenshots. |
| `web/` | Browser host for the shared widgets. |

Read the relevant module header before changing code.
The repository's `AGENTS.md` carries local working rules and validation constraints.

## Ownership

`font::project::Project` is the authoritative in-memory document.
Babelfont owns canonical glyph geometry.
Stable layer and object identities retain exact UFO-only values that Babelfont cannot express.
Norad values are constructed at explicit import, export, and serialization boundaries; they are not a second live font model.

Views read workspace state and dispatch commands.
Application editor code interprets gestures and user intent.
Reusable font behavior belongs in the engine, which has no Xilem, Masonry, dialog, or window dependency.
Native and browser editing use the same canonical operations.

## Change routing

| Change | Start with |
| --- | --- |
| Editor tool or shortcut | `crates/runebender_editor/src/tools.rs`, `src/application/command/` |
| Canvas or panel | `src/application/views/modes/`, `src/application/views/panels/` |
| Theme or reusable control | `assets/themes/default/`, `src/application/design/theme.rs`, `design/tokens.rs`, `design/recipes/` |
| Glyph outline or interpolation | `crates/runebender_core/src/outline/`, `crates/runebender_core/src/font/` |
| UFO or Designspace preservation | `crates/runebender_core/src/font/persistence/`, `crates/runebender_core/src/formats/` |
| Live agent tool | `crates/runebender_core/src/automation/`, `src/application/services/live/` |
| Browser behavior | `web/`, then the shared application source |

The full file tree is in the [source repository](https://github.com/fontgarden/runebender).
For build checks and interface work, see [Development](/docs/development.html) and [Design principles](/docs/design-principles.html).
