#!/usr/bin/env sh
set -eu

BASE_URL="${1:-http://127.0.0.1:4321}"

paths="
/
/download.html
/updates/alpha/appcast.xml
/wasm-editor/
/editor/index.html
/app/index.html
/app/app.js
/app/pkg/runebender_browser.js
/app/pkg/runebender_browser_bg.wasm
/app/build-info.json
/app/pkg/editor.css
/app/pkg/export-worker.js
/app/pkg/runebender_qa_worker.js
/app/pkg/runebender_qa_worker_bg.wasm
/gpui/index.html
/cloud/editor/index.html
/docs
/docs/install.html
/docs/opening.html
/docs/concepts.html
/docs/interface.html
/docs/tools.html
/docs/glyphs.html
/docs/paths.html
/docs/components.html
/docs/masters.html
/docs/spacing.html
/docs/features.html
/docs/color.html
/docs/text.html
/docs/font-info.html
/docs/checking.html
/docs/local-models.html
/docs/local-ai-setup.html
/docs/tutorial-first-glyph.html
/docs/workflows.html
/docs/shortcuts.html
/docs/format.html
/docs/exporting.html
/docs/scripting.html
/docs/troubleshooting.html
/docs/development.html
/docs/code-layout.html
/docs/agents.html
/docs/mcp.html
/docs/antigravity.html
/examples/antigravity/core-working.svg
/examples/antigravity/core-proposal.svg
/examples/antigravity/runebender-core.zip
/images/agent-proof-words.png
/docs/type-design.html
/docs/experiments.html
/docs/architecture.html
/docs/design-principles.html
/docs/known-limitations.html
/docs/metaballs.html
/docs/source-format-allowlist.html
/docs/themes.html
/docs/configuration.html
/docs/faq.html
/docs/glossary.html
/llms.txt
/llms-full.txt
/design-brief-template.md
/agent-capabilities.json
/local-ai-setup-prompt.md
/workshop-local-ai.json
/robots.txt
/sitemap-index.xml
/assets/runebender-app-icon.png
"

for path in $paths; do
  url="${BASE_URL}${path}"
  code="$(curl -L -s -o /dev/null -w '%{http_code}' "$url")"
  if [ "$code" != "200" ]; then
    printf 'FAIL %s %s\n' "$code" "$url" >&2
    exit 1
  fi
  printf 'OK   %s %s\n' "$code" "$url"
done
