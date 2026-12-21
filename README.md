# Saimon Islam

Personal site: projects and experience. [Site](https://symonyeal.github.io/)

`build.py` generates a static page from four TOML content files. The published site makes no third-party requests and needs no application server.

| Path | Contents |
| --- | --- |
| `content/profile.toml` | Name, introduction, contact links |
| `content/factory.toml` | Factory introductions, Rust crates, benchmark and migration data |
| `content/projects.toml` | One entry per project; field meanings at the top of the file |
| `content/resume.toml` | Employers and dates for the experience timeline (not published as a résumé) |
| `build.py` | content → `site/index.html`; `--render` also writes `site/og.png` |
| `site/` | The published folder; `index.html` and `og.png` are generated, commit them; `assets/tree.js` marks projects by crate |
| `tests/` | The page matches the content; local links resolve; no phone number; no résumé published |
| `qa/sources.py` | Card numbers must appear in the origin README; outbound links answer 200 |
| `qa/browser.py` | Edge checks: no horizontal scroll at 360–1440 px, navigation, opening a project, crate marking, outbound links |

## Local preview

```text
python build.py
python -m http.server 8765 --bind 127.0.0.1 --directory site
```

Open http://127.0.0.1:8765/. Opening `site/index.html` directly also works.

## Project entries

1. Add a `[[project]]` block to `content/projects.toml`. Copy numbers only from the project's own README or site.
2. Use `app` for Optimization Factory or `canada` for Canada Data Factory. Omit both for standalone projects.
3. Run `python build.py`, then the checks below.

## Checks

```text
python -m pytest -q
python -m ruff check .
python qa/sources.py                # card numbers against origin READMEs, outbound links
python qa/browser.py                 # with the local server running
```

`python gate.py` runs the first two.

Code: MIT. Text: © Saimon Islam. Font: Inter, SIL Open Font License (`site/assets/fonts/OFL.txt`).
