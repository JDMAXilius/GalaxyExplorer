# Licences and the CREDITS.md row

Part of the `skill-intake` skill. Not legal advice; when a case is not covered here, stop and ask the owner.

## Contents

1. Licence by licence
2. The CREDITS.md section and row format
3. Frontmatter stamp for a skill built from a source

## 1. Licence by licence

**MIT, BSD-2/3, ISC.** Adapting is allowed. The notice requirement attaches to copies of "substantial portions";
we rewrite rather than copy, but credit every source anyway. Our skill keeps `license: MIT` (this repository's
licence, inherited from the Microsoft project it was forked from).

**Apache-2.0** (for example `meta-quest/agentic-tools`, most of `anthropics/skills`). Adapting is allowed under
section 4 with conditions:
- ship the Apache-2.0 text beside the derived files (`.agents/skills/<name>/LICENSE.txt`, mirrored);
- keep the upstream copyright line;
- mark every changed file as modified, for example near the top of `SKILL.md`:
  "Adapted from meta-quest/agentic-tools skills/hz-vr-debug at <sha7>, Apache-2.0, (c) 2026 Meta Platforms, Inc.;
  modified.";
- carry an upstream `NOTICE` file if there is one (`meta-quest/agentic-tools` had none when read on 6 Dec 2026);
- set `license: Apache-2.0 (modified)`.

**Unity Companion License** (Unity's `unity-agent-plugin` skills, XRI sample assets, other Unity-published
samples). Material under it may be used *within* a Unity project. So: use Unity's samples where Unity's package
manager put them, and read Unity's skills for facts; do not rewrite their text into `.agents/skills`, into our C#,
or into anything distributed outside this project. Write our own guidance from Unity's public manual and the CLI's
`--help` output. The `unity-pipeline` skill that `unity pipeline install` adds is a first-party tool install
(D-017 exception), not something we vendor.

**Proprietary** (the Meta Platform Technologies SDK License on the `metavr` npm package and its CDN binary; Meta
packages in general). Use the tool as shipped. Never copy, vendor or commit its files or binaries.

**Source-available** (Anthropic's document skills: docx, pdf, pptx, xlsx). Do not copy or adapt.

**No licence.** All rights reserved. Facts are not copyrightable, so you may read it to learn what is true and then
write everything yourself, citing the public documentation you checked instead.

**Creative Commons (assets, not code).** Handled by the existing asset rows in CREDITS.md ("Assets added by us").

## 2. The CREDITS.md section and row format

`Assets/_sources/CREDITS.md` is a set of Markdown tables. Asset rows use
`| File | What | Source | Licence | Date | Edits |`. Skills and tools get their own section with the same spirit,
added at the end of the file the first time it is needed:

```markdown
## Agent skills, tools and code we read (D-017)

Every outside skill, plugin, MCP server, CLI or code source an agent read to build something in this repository.
"How used" is one of: rewritten (our words, the source credited), adapted (Apache-2.0, modified, licence shipped),
used as shipped (first-party tool, nothing copied), read only (facts, no text).

| Our file | Source (repo @ full commit, path) | Licence | Date read | How used | Notes |
|---|---|---|---|---|---|
```

Row rules:
- **Our file**: the path we created (`.agents/skills/<name>/SKILL.md`, a C# file, a tool wrapper), or `none` for a
  tool used as shipped.
- **Source**: `<owner>/<repo> @ <40-character sha>`, then the path inside it; for a package
  `<pkg>@<exact version>` and its integrity hash; for a page, the URL and the date it was read.
- **Licence**: the SPDX id or the licence's name as written in the source.
- **Date read**: `YYYY-MM-DD`.
- **How used**: one of the four words above.
- **Notes**: what was dropped and why (for example "URP and OVR steps dropped"), and the intake ticket id.

Illustrative row (placeholders, not a real record):

```markdown
| `.agents/skills/quest-device-run/SKILL.md` | meta-quest/agentic-tools @ <40-char sha>, skills/hz-vr-debug/SKILL.md | Apache-2.0 | 2026-12-06 | adapted | Unreal and FMOD branches dropped; per-eye check added; LICENSE.txt shipped; R0-P2-05 |
```

A first-party tool used as shipped still gets a row (version instead of SHA), so the pinned version is on record:

```markdown
| none | Meta `metavr` 1.11.0 (npm `@meta-quest/metavr@1.11.0`, terminal machine) | Meta Platform Technologies SDK License | 2026-12-06 | used as shipped | D-017 exception; local-scope MCP only |
```

## 3. Frontmatter stamp for a skill built from a source

```yaml
license: Apache-2.0 (modified)          # or MIT when the text is wholly ours
compatibility: "Unity 6000.6.0f1, Built-in RP, OpenXR 1.18, XRI 3.6.0, XR Hands 1.9.0, Input System 1.20, Meta Quest 3 (Android, Single Pass Instanced)"
metadata:
  version: "1.0"
  verified: "YYYY-MM-DD"
  sources: "<owner>/<repo>@<sha7> <path>; <second source>"
```

Bump `version` on any behavioural change to the skill and update `verified` whenever it is re-checked against the
tool versions in `compatibility`.
