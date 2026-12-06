# tools/checks — static checks (R1-P1)

Checks that run anywhere, without Unity: in the cloud session, in the terminal session, and in CI on every push
(`.github/workflows/checks.yml`). Python 3 standard library only, so `python3 -I` works on Linux CI and on Windows.

```
python3 -I tools/checks/run_all.py            # self-tests, then every check; summary table; exit 1 on any failure
python3 -I tools/checks/run_all.py --quiet    # only failing output plus the summary
python3 -I tools/checks/<check>.py --help     # what a check does, its options and its blind spots
python3 -I tools/checks/<check>.py --self-test
```

`run_all.py` runs each check's `--self-test` first. The self-tests seed violations in memory and prove the check goes
red on them, which is how CI demonstrates FX-QA-01 (banned API), FX-QA-02 (shader without stereo macros, with
`#pragma geometry`, with target 5.0) and FX-QA-03 (a new singleton and a new `Find*` rejected by the ratchet) on every
run, without a seeded file in the repo.

`-I` (isolated mode) drops the script's folder from `sys.path`, so the checks load `_common.py` by explicit path.
Keep it that way: never `import _common`, and never add a module here named like a stdlib one.

## The checks

| Check | Fails on | Configuration |
|---|---|---|
| `banned_api.py` | `UnityEngine.Input` / bare `Input.<member>`, `GetInstanceID(`, `CompilePlayerScripts`, `SendMessage(` / `SendMessageUpwards(` / `BroadcastMessage(` in first-party C# code (comments and strings are blanked first) | `banned_api_allow.txt` (none today; file absent) |
| `stereo_macros.py` | a first-party `.shader` with `#pragma vertex` but without `UNITY_VERTEX_OUTPUT_STEREO` and `UNITY_SETUP_INSTANCE_ID` (or `UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO`), counting project includes; `#pragma geometry`; hull/domain; `#pragma target` > 4.5. Lists `DrawProcedural*`/`DrawMeshInstanced*` C# sites as **warnings only** | `stereo_allow.txt` |
| `budgets.py` | a ratchet counter above its ceiling: singletons, runtime `Find*`, `Resources.Load`, `Update`/`LateUpdate`/`FixedUpdate`, `InvokeRepeating`, UI polling, runtime files > 600 lines | `budgets.json` |
| `docs_links.py` | a relative markdown link in `docs/**/*.md`, `CLAUDE.md`, `AGENTS.md`, `README.md` that names a missing file (exact case) | `docs_links_allow.txt` |
| `skills_mirror.py` | a skill in `.agents/skills/` whose `.claude/skills/` copy is missing, has a different file set, a different SKILL.md body, a changed `name`/`description` (or any other canonical frontmatter field), or a differing file (FX-GOV-04) | — |
| `asset_graph.py` | informational in `run_all`; `simulate-delete` exits 1 when a deletion would leave a dangling guid reference | — |

### Scope

*First-party* means `Assets/**` minus the vendored folders `Samples/`, `TextMesh Pro/`, `external/`, `Packages/`,
`third_party/`, `SpritePlayable/` (defined once in `_common.py`). `Assets/Cosmic/` compiles only with `COSMIC_REWORK`
(CS-334): banned APIs and shader rules apply to it and are reported in their own section; the budgets leave it out
until it ships. Vendored shaders are summarised as info, never failed.

`budgets.py` measures *runtime* code: it drops files under an `Editor/` folder, files owned by an Editor-only asmdef,
and lines a player build does not compile. The preprocessor is evaluated three-valued — `UNITY_EDITOR` is false,
every other symbol unknown — so `#if UNITY_EDITOR` blocks and the `#else` of `#if !UNITY_EDITOR` drop out, while
`#if UNITY_EDITOR || DEVELOPMENT_BUILD` stays in (a development build compiles it).

## Ratchets and allowlists

**Budgets.** `budgets.json` holds a ceiling per counter. A change may lower a count, never raise it. When a count
drops, the check passes and prints a hint; lock the gain in with

```
python3 -I tools/checks/budgets.py --update      # refuses (exit 1) if any count is above its ceiling
python3 -I tools/checks/budgets.py --list find_calls    # every site of one counter ('all' for every counter)
```

Raising a ceiling is an owner decision: record it in `docs/decisions.md` and edit the JSON by hand in the same commit.
R4 drives the ceilings to their targets (FX-ARC-03: ≤ 3 singletons, 0 runtime `Find*` outside Boot; FX-ARC-05: no
runtime file > 600 lines; FX-UI-10: 0 UI polling).

**Allowlists** exist only for genuinely pre-existing, ticketed defects, so CI could start green and still fail on
anything new. Every check warns about an entry that no longer matches anything: delete it in the commit that fixes
the defect. Never add an entry for something you just introduced.

| File | Format | Today |
|---|---|---|
| `banned_api_allow.txt` | `Assets/path.cs: <trimmed source line>` (matched on content, not line number) | absent — no hits after comment/string stripping |
| `stereo_allow.txt` | one shader path per line, ` #` comment; excuses `stereo-macros` only | `screen_compose_shader`, `screen_clear_shader` → R2-P2-01 |
| `docs_links_allow.txt` | `source.md -> target`; reseed with `docs_links.py --write-allowlist` | empty — no broken links when seeded |

## asset_graph.py

The GUID reachability graph: every `Assets/**/*.meta` guid mapped to its file; roots are the enabled build scenes,
everything under a non-Editor `Resources/` folder (and `StreamingAssets/`), and assets referenced from
`ProjectSettings/*.asset`; edges are the guids each YAML asset (or its `.meta`) and each asmdef mentions.

```
python3 -I tools/checks/asset_graph.py unreachable [--summary] [--all]
python3 -I tools/checks/asset_graph.py why Assets/materials/foo.mat
python3 -I tools/checks/asset_graph.py simulate-delete Assets/models/old/ Assets/Textures/x.png
python3 -I tools/checks/asset_graph.py --json unreachable
```

On 6 Dec 2026: 2,134 files under `Assets/` (excluding `.meta`), 1,193 reachable, 941 unreachable (632 of them
first-party including `Assets/Cosmic`, 354 MB).

**Unreachable is not unused.** The graph cannot see C# type references (scripts compile into the build regardless;
`AddComponent<T>` leaves no guid), shader `#include`, `Resources.Load`/`Shader.Find` strings, package assets (their
guids do not resolve here), binary-serialised assets, or native plugins. Use `simulate-delete` before deleting
anything, and still prove the deletion in the editor (the rework's safe deletion rule, `docs/rework/`).

## Blind spots of the other checks

- `banned_api.py`: an alias such as `using I = UnityEngine.Input;` is caught on the `using` line, but a type of our own
  named `Input` would be flagged too (rename it). A method of ours called `SendMessage(` is flagged; rename it.
- `stereo_macros.py`: per file, not per pass — a multi-pass shader where one pass forgets the macros passes if another
  pass has them. Include paths built from macros are not followed. The draw-site rule waits on the [TERM] measurement
  of whether BiRP applies the Single Pass Instanced instance multiplier (the row next to CS-118).
- `budgets.py`: singletons are `static <Type> Instance` plus subclasses of a generic singleton base; a global exposed
  as `Current`, `Main` or a plain static field is not counted. `transform.Find` and `GetComponent` are not `Find*`.
  UI polling is a heuristic (the file uses `UnityEngine.UI`, `TMPro` or `UIElements`, or sits in a `ui`/`ui2`/
  `menu_scripts` folder).
- `docs_links.py`: anchors are not checked against headings; HTML `<a href>` is not parsed.

## Adding a check

One script per check, `main()` returning the exit code, `--root` and `--self-test` options, stdlib only, load
`_common.py` with the same `load_common()` stanza as the others, then add it to `CHECKS` in `run_all.py` and to the
table above.
