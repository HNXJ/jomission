# Gate receipt, LANSA score cycle 2026-11-28

Text tested: commit `258a6aa` (the last commit that changed `paper/jomission_lansa/`). `a68be53` and the commits after it changed only `docs/` (checked: `git diff --stat 258a6aa a68be53` lists only `docs/OPEN.md`, the plan and the cycle report).
Run by the dispatcher in `/home/hamm/workspace/dev/jomission-lansa` after `git lfs pull`. Raw logs were kept in the session scratch folder and are not tracked; the counts below are the lines read from them.

| Check | Command | Result |
|---|---|---|
| Build, final pass | `latexmk -pdf -interaction=nonstopmode -outdir=<scratch> main.tex` in `paper/jomission_lansa` | rc 0; `^!` error lines 0; "undefined" lines 0; "LaTeX Warning" or "Package ... Warning" lines 0; 37 pages |
| Build, baseline at `8bdcbfd` | same | rc 0; 0 errors, 0 undefined, 0 LaTeX warnings, 37 pages |
| Source hashes | `sha256sum -c paper/jomission_lansa/data/sources_sha256.txt` from the repo root | 268 OK |
| Confirmed runs | `python3 scripts/check_confirmed_runs.py` | rc 0; "OK: confirmed setting identified from its run records and the text is scoped to it" |
| Line 480 of `results.tex` | `sed -n '480p' ... \| md5sum` | `40e9cfb5a966eaca45af211f0538abc3` (unchanged since the cycle started) |

Not run: `project_check.py` (needs the venv; the handoff asks for it before a push).

What this receipt does not show: that every source file the text cites is in the 268-entry manifest (rubric M4 asks for
that, and was not checked), and any count of numbers in discussion, methods, supplement or tables (M3).
