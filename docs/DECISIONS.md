# Decisions

Each entry: the decision, the alternatives, the reason, the date. Superseded designs are in the git history.

## Design (current)

- **Static pages generated from TOML** (2026-10-20). Alternatives: hand-written HTML (the résumé page
  and PDF drift apart); JSON rendered by JavaScript (content invisible without script, slower first
  paint). `tomllib` is in the standard library, so the build has no dependency.
- **No résumé on the site** (2026-12-15, owner's instruction): contact is email, GitHub and LinkedIn only.
  `content/resume.toml` feeds only the experience timeline.
- **Projects first, as a tree** (2026-12-15, after the owner rejected the consulting-deck version: action
  titles, stat strip, section numbers and big key numbers read as gimmicky and AI-written). The Optimization
  Factory is the root node, linked to its repository, with its crates and the Biq Mac exhibit; its applications
  hang from it. Selecting a crate marks the projects that use it. Each project shows its title (linked to its
  site, else its code), one line on what it does and its methods; clicking opens the question, approach,
  results, key result, limits and the owner's part. Plain section labels, no action titles.
- **Experience timeline**: work, then education; bars coloured by country (palette checked for colour-blind
  separation); labels are the role, with the organisation below. Inter only, white page, blue for links and
  selection.
- **Card fields** are `finding`, `methods`, `crates`, `stat` and `stat_label`, beside the write-up fields
  (problem, approach, results, limits, contribution), which the opened project shows.
- **Projects are listed in `content/projects.toml` order**, twelve at 2026-11-08, each with a `source`
  field naming the README section and revision it was copied from.
- **Card numbers are checked against the origin README** (2026-11-08): `qa/sources.py` lists every
  card number that the repository README at HEAD does not contain, and every outbound link that
  does not answer 200. It runs locally. A number that moves in a README fails the check, so the card is
  re-copied.

## Résumé

- **Transcription of the owner's Word master** (2026-10-20). Omitted: phone number. Corrected:
  "aSaimon" → "Saimon"; "PostGRE" → "PostgreSQL"; "SciPy PuLP" → "SciPy, PuLP"; "Excel- VBA" →
  "Excel VBA"; "Sharepoint" → "SharePoint"; "Coordinated in the development" → "Coordinated the
  development"; "evaluates" → "evaluate"; "premier provider" → "principal provider"; "Anesthesia"
  lower-cased mid-sentence; "modeling" → "modelling". Added from the thesis title page: thesis title
  and senior supervisor. Added: Washington and Lee's location (Lexington, VA).
- **Owner's answers** (2026-10-20): no AI-assistance disclosure; the four SFU research-assistant
  percentages (15%, 30%, 25%, 18%) removed, each bullet keeps the work it describes, counts (50+,
  10+, 20+, 15+) unchanged; skills gained JavaScript and an "Optimization and mathematics" line
  (Gurobi, CPLEX, HiGHS, SCIP, Pyomo, SageMath), all evidenced by the résumé bullets or the public
  repositories; LinkedIn URL confirmed. The headshot and status line would come from LinkedIn, which
  refuses automated access, so they are optional fields (`photo`, `status` in `content/profile.toml`)
  awaiting the owner's files.
- **Re-transcribed from the current Word master** (`Saimon Islam Master Original Resume.docx`, which the
  owner rewrote 2026-11-01 to 2026-11-03), 2026-11-07: Government of Yukon role added, Incepta role and
  University of Edinburgh exchange added, SFU research bullets replace the earlier ones, ATA dated
  Dec 2020, summary, skills and courses as in the master. The contact line follows the master's header
  ("No sponsorship required · Willing to relocate"); phone still omitted. The master's Projects and
  activities sections are not transcribed: the projects are on the home page. Education entries may
  omit GPA and awards (the exchange semester has neither).
- **Thesis link** moved to `thesis/2024/deposited.pdf`; the old manuscript path returned 404.

## Project cards, 2026-11-07

- **Rechecked against each repository's README on `main`.** Corrected: Electric Fleet (four certified
  optima; duals come from the simplex LP, not an interior-point master), MMA counts, Renter Cost
  Burden (now the Canadian atlas, not the US county study), Electricity (Dantzig–Wolfe, random-system
  agreement and the archived battery backtest are no longer in the repository), Resilient Supplier
  Panels (branch and bound, 2 µs median, releases link). Language tags follow each repository.
  Added: Minimal Metabolic Interventions, Canada Regional Profiles, Open-Source Watch (crediting
  IRONSIGHT).
- **Agent instruction files** (`CLAUDE.md`, `AGENTS.md`) and local tooling notes removed from the
  published tree.

## Open

See [OPEN.md](OPEN.md).
