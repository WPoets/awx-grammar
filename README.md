# awx-grammar

The TextMate grammar for Awesome Enterprise (AWX) shortcodes. One definition for the docs site, VS Code and anything built on Shiki or Phiki.

## Changing it

1. Edit `build.py`, not the JSON.
2. Run `python3 build.py`.
3. Copy `syntaxes/awx.tmLanguage.json` into the highlighter plugin's `grammars/` folder and raise `AWXH_VERSION`, which also clears its cache.

When AWXP adds syntax, these are the places to look:

| New syntax | In `build.py` |
|---|---|
| Control-flow tag (`if.*`, `loop.*`) | `FLOW` |
| Type cast (`int:`, `get:`) | `TYPES` |
| Tag whose body is SQL, CSS or JSON | `repo["embedded"]`, and the exclusions in `close` and `close-late` |

Ordinary services need no change: any `[name.space ...]` tag is recognised.

## VS Code

Copy this folder to `~/.vscode/extensions/awx-grammar` and restart. Files ending in `.awx` are picked up.
