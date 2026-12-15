# Skill audit metadata reference

This document defines the optional `metadata.audit-area` frontmatter field for Straddle skills, its JSON Schema, and its release validation rules. It is for skill authors and Wizard maintainers. It does not document general plugin packaging or release cuts; see [packaging.md](packaging.md) for those workflows.

Skills declare `metadata.audit-area` inside the existing `metadata` mapping of `skills/<name>/SKILL.md` so the Straddle Wizard can expose targeted audit subcommands (`straddle-wizard audit <area>`) directly from a plugin release without modifying Wizard itself.

## Frontmatter shape

Declare `audit-area` as an optional scalar string under `metadata` in `skills/<name>/SKILL.md`.

```yaml
---
name: straddle-audit
description: Review or troubleshoot an existing Straddle integration.
metadata:
  version: 0.1.0
  audit-area: full
---
```

A targeted audit skill declares its area slug the same way:

```yaml
---
name: straddle-audit-webhooks
description: Audit Straddle webhook verification and retry handling.
metadata:
  version: 0.1.0
  audit-area: webhooks
---
```

The machine-readable schema lives in [skill-metadata.schema.json](../scripts/schemas/skill-metadata.schema.json).

## Field rules

`scripts/kit-release` enforces the following rules at the `plugin_facts` boundary during `build`, `generate`, and `check`:

- **Optional field.** Any skill or bundle may omit `metadata.audit-area`. A plugin bundle with zero declarations remains valid.
- **Mapping location.** Declare `audit-area` under `metadata`, never as a top-level frontmatter key.
- **Scalar string grammar.** Values must be non-empty strings of 1 to 64 ASCII characters matching `^[a-z0-9]+(?:-[a-z0-9]+)*$` (lowercase letters, digits, and single hyphens between segments).
- **YAML quoting.** Quote any slug that starts with a digit, such as `"401"`, `"2026-10-05"`, or `"3ds"`. Also quote `null`, `true`, `false`, `y`, `n`, `yes`, `no`, `on`, and `off`. These rules keep slugs strings across YAML readers. Single and double quotes both work.
- **Rejected values.** Release validation rejects empty values, whitespace-only values, YAML lists or mappings, values longer than 64 characters, uppercase or punctuation characters, duplicate `audit-area` keys in one file, and collisions across skills.
- **Reserved default.** `full` is reserved for the default full audit invoked by bare `straddle-wizard audit`. `skills/straddle-audit/SKILL.md` declares `metadata.audit-area: full`.
- **Bundle uniqueness.** At most one skill in a plugin bundle may declare a given `audit-area` value, including `full`.

## Consumer and compatibility contract

The metadata shape keeps new plugin bundles compatible with older Wizards and keeps newer Wizards compatible with older plugin bundles:

- **Older Wizards reading new bundles.** Existing Wizard releases read `name`, `description`, and `metadata.version` from `SKILL.md` and ignore additional keys under `metadata`. Adding `metadata.audit-area` requires no Wizard version bump.
- **Newer Wizards reading older bundles.** When no skill in a bundle declares `metadata.audit-area: full`, bare `straddle-wizard audit` falls back to `straddle-audit`. When a requested targeted area has no matching declaration in the bundle, Wizard rejects the unknown area instead of silently running a different skill.
- **Release manifest output.** When `scripts/kit-release generate` builds `kit/manifest.yaml` at a release cut, each skill entry that declares `metadata.audit-area` records `audit_area` alongside `name`, `version`, and `sha256`. Skills without `metadata.audit-area` omit `audit_area`, so bundles without declarations produce unchanged skill entries.
