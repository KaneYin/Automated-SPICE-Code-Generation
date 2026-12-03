# Slides

Final presentation for ECE 594. Every number on a slide comes from `EXPERIMENT_LOG.md`
or `VIZ/data/`; figures come from `VIZ/figures_academic/`.

```sh
# Rebuild the figures first (needs the local runs/ directory)
VIZ_THEME=academic .venv/bin/python VIZ/make_figures.py
# Fill the team's deck with the project content
python slides/build_final.py slides/team_source.pptx slides/ECE594_Final.pptx
```

| File | What it is |
| --- | --- |
| `team_source.pptx` | The team's deck (UIC template): title, motivation, benchmark and Q&A slides |
| `build_final.py` | Replaces the content slides of `team_source.pptx` and writes `ECE594_Final.pptx` |
| `ECE594_Final.pptx` | The final deck |
| `build_deck.py` | Earlier generator for the course template; writes `ECE594_Final_Draft.pptx` (not tracked) |

Requires `python-pptx` and Pillow.
