# Capability Settings: MCP, Plugins, Skills, Subagents & Usage

This page covers the Node-side modules under `src/core` that back the settings panel's capability pages. Each module answers one question about the agent CLIs installed on the machine — *which MCP servers would my agents start? which skills, plugins and subagents will they load? how much usage has accumulated?* — reads the answer directly from CLI-owned configuration on disk, and normalizes it into a row type from `shared/types` that the renderer can display as-is. Only two of the modules ever write, and both writes are deliberately minimal.

## The read-don't-own contract

The module headers state the philosophy directly:

- termsprawl does not host MCP servers and does not rewrite the CLIs' configuration. Each CLI declares its own servers and launches them; the panel can only honestly report what it reads (`settings-mcp.ts` L3–L6).
- "Not installed" and "nothing configured" are the same outcome: a missing file or directory yields an empty list, never an error. Half-written JSON or manifests are skipped rather than fatal.
- The only app-driven mutations are reversible and surgical:
  - **Skills** enable/disable by moving the skill folder between the scanned root and a sibling `skills-disabled/` directory. Nothing is ever deleted (`settings-skills.ts` L5–L7).
  - **Plugins** enable/disable by flipping one boolean inside the CLI's own `[plugins."<name>@<marketplace>"]` table, "leaving every other byte of the file alone" (`settings-plugins.ts` L200–L204).
- There is no in-memory cache: every discovery call re-reads disk, so the filesystem is the single source of truth.

## Module map and call chain

```mermaid
flowchart LR
    subgraph Pages["Settings capability pages"]
        PMcp["MCP Servers"]
        PPlug["Plugins"]
        PSkill["Skills"]
        PSub["Subagents"]
        PUsage["Usage"]
    end
    subgraph Core["src/core"]
        M["settings-mcp.ts"]
        P["settings-plugins.ts"]
        S["settings-skills.ts"]
        A["settings-subagents.ts"]
        U["settings-usage.ts"]
    end
    PMcp --> M
    PPlug --> P
    PSkill --> S
    PSub --> A
    PUsage --> U
    M -->|read| Cl["~/.claude.json"]
    M -->|read| Cx["~/.codex/config.toml"]
    S -->|read + rename| Sk["~/.claude/skills<br/>~/.codex/skills<br/>skills-disabled/"]
    P -->|read| Ca["~/.claude/plugins/cache<br/>~/.codex/plugins/cache"]
    P -->|read + write flag| Cx
    A -->|read| Ag["~/.claude/agents/*.md<br/>~/.codex/agents/*.toml"]
```

The chain is one-way per request: a settings page asks for a capability inventory; the corresponding `settings-*.ts` function resolves its roots from the home directory, performs synchronous `node:fs` reads, parses and normalizes each item, and returns a deterministically sorted array. Toggle actions call the two setters and then re-discover, so the panel never holds a shadow copy of CLI state. All rows are typed by `../shared/types`: `SettingsMcpServer`, `SettingsSkill`, `SettingsPlugin`, `SettingsSubagent`, and `UsageStats`.

| File | Backs | Key exports | Disk artifacts |
|---|---|---|---|
| `settings-mcp.ts` | MCP Servers page | `mcpFiles`, `parseClaudeMcp`, `parseCodexMcp`, `inventoryMcp` | `~/.claude.json`, `~/.codex/config.toml` |
| `settings-skills.ts` | Skills page | `skillRoots`, `discoverSkills`, `setSkillEnabled`, `disabledDirFor`, `DISABLED_DIR` | `~/.claude/skills`, `~/.codex/skills`, sibling `skills-disabled/` |
| `settings-plugins.ts` | Plugins page | `pluginRoots`, `pluginEnabledStates`, `discoverPlugins`, `setPluginEnabled` | plugin caches + `~/.codex/config.toml` |
| `settings-subagents.ts` | Subagents page | `agentRoots`, `discoverSubagents` | `~/.claude/agents/*.md`, `~/.codex/agents/*.toml` |
| `settings-usage.ts` | Usage aggregates | `UsageSample` (+ reducer below the captured slice) | samples carried by chat-node assistant messages |

## MCP servers

**Roots and formats** (`mcpFiles`): `~/.claude.json` (JSON, agent `claude`) and `~/.codex/config.toml` (TOML, agent `codex`). Two shapes exist in the wild and are read separately.

**Claude parser** (`parseClaudeMcp`) wraps `JSON.parse` in a try/catch and returns `[]` on failure — "a half-written config is not a discovery failure". It reads the `mcpServers` object, coerces `args` to strings only when it is an array, and normalizes each entry through `toServer`. Output is sorted by name within the file.

**Codex parser** (`parseCodexMcp`) is intentionally line-based rather than a full TOML parser. It matches section headers of the form `[mcp_servers."x"]`, `[mcp_servers.'x']`, or `[mcp_servers.x]`; any other `[...]` table line flushes the current entry and ends the block; the final entry is flushed at EOF. Only `command`, `url`, and `args` are recognized. `args` goes through `tomlArray`, a quote-aware split so `["a", "b c"]` becomes `['a', 'b c']`; `command` and `url` go through `tomlString`, which strips surrounding quotes.

**Normalization** (`toServer`): `transport` is `http` when a `url` is declared, otherwise `stdio`; `detail` is the URL, or `command` plus args joined by spaces, falling back to `(no command or url declared)`; `id` is `${agent}:${name}`.

**Inventory** (`inventoryMcp`): reads each file, returns `[]` for that file when `readFileSync` fails (CLI may not be installed), dispatches on the declared `format`, and sorts every server across all files by `id`.

## Skills

**Roots** (`skillRoots`): `~/.claude/skills` and `~/.codex/skills`. The disabled location defaults to the sibling `skills-disabled/` directory, computed by `disabledDirFor`; a `SkillRoot` may override it via `disabledPath`.

**What counts as a skill** (`readSkill`): a folder containing a readable `SKILL.md`; a folder without it is not a skill. Identity is the **folder name**, not the front-matter id — the folder is what the toggle moves, and an enabled and a parked folder can legitimately share a front-matter id. The disabled copy gets its own id, `${source}:disabled:${name}`, so the panel can address it and put it back. Display name resolves front-matter `name` → first `# heading` → folder name. Description resolves front-matter `description` (handling inline, quoted, and folded/literal block scalars `>`/`|` by consuming indented continuation lines) → first paragraph that is neither title nor front matter, truncated to 240 characters.

**Toggle** (`setSkillEnabled`):

```mermaid
stateDiagram-v2
    [*] --> Enabled: folder present under ~/.claude/skills or ~/.codex/skills
    Enabled --> Disabled: setSkillEnabled(id, false)<br/>renameSync into skills-disabled/
    Disabled --> Enabled: setSkillEnabled(id, true)<br/>renameSync back into the scan root
```

The function re-discovers to find the skill by id and throws on an unknown id — that means the panel is out of sync with disk. It returns early when the state already matches, throws when the destination already exists (overwriting a skill folder would be data loss, not a convenience), ensures the disabled directory exists with `mkdirSync(..., { recursive: true })`, and performs exactly one `renameSync`. No deletion path exists in the module.

## Plugins

**Roots** (`pluginRoots`): `~/.codex/plugins/cache` (manifest dir `.codex-plugin`), `~/.claude/plugins/cache` (`.claude-plugin`), and the older Claude layout `~/.claude/plugins` without the `cache/` level.

**Manifests and versions**: a plugin version directory holds `<manifestDir>/plugin.json` (`name`, `version`, `description`). `pluginVersionDir` accepts the plugin dir itself when it directly contains a manifest, otherwise scans version subdirectories that have one and picks the newest via `compareVersions`. That comparator splits on non-word characters and compares numeric segments numerically, so `1.10` beats `1.8` — a plain string sort would let a stale cache entry win the race. A manifest that fails to parse is treated as a missing plugin.

**Enabled state** (`pluginEnabledStates`) reads `~/.codex/config.toml`: it tracks `[plugins."key"]` tables and records `enabled = true|false` for each; any other `[table]` header closes the current table; a missing file yields an empty map.

**Discovery** (`discoverPlugins`) walks marketplace → plugin, resolves the version directory, reads the manifest, and produces a row with `id = ${agent}:${manifest.name ?? folder}@${marketplace}`, `enabled` from the state map, plus feature counts: `skills` counts `SKILL.md` files under `skills/` up to 3 levels, `agents` counts `.md|.toml|.yml|.yaml` files under `agents/` up to 2 levels; both skip `node_modules`, `assets`, `tests`, `dist`, `build`, `coverage`, and `.git`, because walking fixture trees was most of the scan cost for zero information. Duplicate ids across roots collapse to the entry with more skills+agents. Sort is enabled-first, then name. Callers may inject `enabledStates` to override the on-disk read.

**Toggle** (`setPluginEnabled`), the only config rewrite in the family:

```mermaid
sequenceDiagram
    participant Page as Plugins page
    participant Core as settings-plugins.ts
    participant Cfg as ~/.codex/config.toml
    Page->>Core: discoverPlugins(roots, configPath)
    Core->>Cfg: pluginEnabledStates() reads [plugins."<key>"] enabled
    Core-->>Page: SettingsPlugin[] with enabled flag
    Page->>Core: setPluginEnabled(configPath, "<name>@<marketplace>", next)
    alt table exists
        Core->>Cfg: locate table, then its end (next [ header)
        Core->>Cfg: rewrite only the enabled key
    else table missing
        Core->>Cfg: append [plugins."<key>"] + enabled = next
    end
```

If the header line is absent, the function appends the table and the flag (normalizing the trailing newline). If present, it scans forward to where that table ends — the next top-level `[...]` header — and, per the doc comment, rewrites exactly one key inside the table while leaving every other byte untouched. "Installed" is the cache inventory; "enabled" is the CLI's own flag, which is why the page can offer a toggle without inventing state.

## Subagents

**Roots** (`agentRoots`): `~/.claude/agents` (`md`) and `~/.codex/agents` (`toml`). Both CLIs define reusable subagents as files in their own config tree, and both declare what those agents may do.

**Claude parsing** (`fromClaude`): requires a `---` front-matter block and a `name` scalar, otherwise the file is skipped. It also reads `description`, `tools` and `mcpServers` via `listUnder` (block form with `- item` lines, or inline `[a, b]`), and `permissionMode`. The row's `detail` composes these, e.g. `acceptEdits mode · 2 MCP`.

**Codex parsing** (`fromCodex`): requires `name = "..."`. It reads `description`, `sandbox_mode`, counts every `enabled_tools = [...]` array anywhere in the file for the tool count, and counts `[mcp_servers.` occurrences for the MCP count. Its `detail` uses the raw sandbox mode, e.g. `workspace-write · 1 MCP`.

**Discovery** (`discoverSubagents`) walks each root, keeps only files with the expected suffix, skips non-files and unreadable files, and sorts by agent then name. One deliberate omission is called out in the header: there is no model picker, because the model a subagent runs on belongs to the CLI, and "faking that control would be worse than not having it".

## Usage

`settings-usage.ts` defines `UsageSample { date, provider, model, inputTokens, outputTokens, cost, sessionSeconds? }`, a shape structurally compatible with the assistant messages persisted inside chat nodes, and imports `UsageStats` from `shared/types` as the aggregate the UI renders. The captured slice establishes the sample shape and the aggregate contract; the reducer that folds samples into `UsageStats` lives below the captured window.

## Boundary conditions at a glance

| Situation | Behavior | Where |
|---|---|---|
| CLI config file or root missing | empty list, never an error | every discovery function |
| Malformed JSON / manifest | item skipped | `parseClaudeMcp`, `readManifest` |
| Unrelated `[table]` in Codex TOML | ends the block being read | `parseCodexMcp`, `pluginEnabledStates` |
| Folder without `SKILL.md` | not a skill | `readSkill` |
| Unknown skill id or root | throws | `setSkillEnabled` |
| Skill toggle destination exists | throws (data-loss guard) | `setSkillEnabled` |
| Plugin table absent | appended with the flag | `setPluginEnabled` |
| Plugin cached twice / in two roots | newest version; richer duplicate | `compareVersions`, dedup |
| Subagent missing required `name` | skipped | `fromClaude`, `fromCodex` |

Two invariants make the UI stable across refreshes: every id is deterministic and agent-prefixed (`claude:…`, `codex:…`), so a flat list can address rows reliably; and every list has an explicit sort (MCP by id, skills and plugins enabled-first, subagents by agent then name).

## Extension points

- **Add a CLI**: append one descriptor to `mcpFiles`, `skillRoots`, `pluginRoots`, and `agentRoots`; the `format` and `manifestDir` fields select the parser.
- **Relocate disabled skills**: set `SkillRoot.disabledPath` instead of the default sibling directory.
- **Override plugin state**: pass `enabledStates` explicitly to `discoverPlugins` (testability, or state read from elsewhere).
- **New manifest layout**: `PluginRoot.manifestDir` is per-root, so a new convention slots in without touching the walk.
- **Parser-level reuse**: `parseClaudeMcp` and `parseCodexMcp` are exported for direct unit testing.
- **Scan-cost tuning**: the `SKIP_DIRS` set and the depth constants in the two `countUpTo` calls control how deep plugin feature counting goes.

## Sources

Sources: [src/core/settings-mcp.ts](https://github.com/dazeb/termsprawl/blob/d97b8f05b6c61f73143b1797ee3374e14e992573/src/core/settings-mcp.ts#L1-L141), [src/core/settings-skills.ts](https://github.com/dazeb/termsprawl/blob/d97b8f05b6c61f73143b1797ee3374e14e992573/src/core/settings-skills.ts#L1-L146), [src/core/settings-plugins.ts](https://github.com/dazeb/termsprawl/blob/d97b8f05b6c61f73143b1797ee3374e14e992573/src/core/settings-plugins.ts#L1-L221), [src/core/settings-subagents.ts](https://github.com/dazeb/termsprawl/blob/d97b8f05b6c61f73143b1797ee3374e14e992573/src/core/settings-subagents.ts#L1-L138), [src/core/settings-usage.ts](https://github.com/dazeb/termsprawl/blob/d97b8f05b6c61f73143b1797ee3374e14e992573/src/core/settings-usage.ts#L1-L56)
