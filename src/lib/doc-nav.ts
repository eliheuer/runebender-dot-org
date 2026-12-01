/** The documentation groups, in the order the sidebar shows them.
 *
 * The sidebar is the only place a group name appears; a page title
 * comes from the page itself. */
export type DocLink = { slug: string; label?: string; href?: string };
export type DocGroup = { label: string; links: DocLink[] };

export const docGroups: DocGroup[] = [
  {
    label: "Start",
    links: [
      { slug: "index", label: "Overview", href: "/docs" },
      { slug: "install" },
      { slug: "opening" },
      { slug: "concepts" },
      { slug: "interface" },
    ],
  },
  {
    label: "Editing",
    links: [
      { slug: "tools" },
      { slug: "metaballs" },
      { slug: "glyphs" },
      { slug: "paths" },
      { slug: "components" },
      { slug: "masters" },
      { slug: "spacing" },
      { slug: "features" },
      { slug: "color" },
      { slug: "text" },
      { slug: "font-info" },
      { slug: "checking" },
    ],
  },
  {
    label: "AI",
    links: [{ slug: "agents" }, { slug: "mcp" }, { slug: "antigravity" }, { slug: "type-design" }, { slug: "experiments" }, { slug: "local-models" }, { slug: "local-ai-setup" }],
  },
  {
    label: "Learn",
    links: [
      { slug: "tutorial-first-glyph", label: "Draw a Glyph" },
      { slug: "workflows" },
    ],
  },
  {
    label: "Architecture and code",
    links: [{ slug: "architecture" }, { slug: "code-layout" }, { slug: "design-principles" }, { slug: "development" }],
  },
  {
    label: "Reference",
    links: [
      { slug: "shortcuts" },
      { slug: "configuration" },
      { slug: "themes" },
      { slug: "format" },
      { slug: "source-format-allowlist" },
      { slug: "known-limitations" },
      { slug: "exporting" },
      { slug: "scripting" },
      { slug: "troubleshooting" },
      { slug: "faq" },
      { slug: "glossary" },
    ],
  },
];
