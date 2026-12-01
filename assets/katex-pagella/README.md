# Pagella fonts and metrics for KaTeX

Both commands below are run from the project root.

This keeps KaTeX's renderer and layout data, but substitutes
TeX Gyre Pagella Math for KaTeX's ordinary `Main` and math-italic font roles.
KaTeX's specialist AMS, calligraphic, Fraktur and scalable delimiter fonts are
left unchanged.

ASCII `Y` was once remapped to Pagella's upright capital Y, on the grounds that
the italic one looked odd. That put the decks at odds with the Beamer half of
the course, which sets maths with `tgpagella` + `newpxmath` and so keeps the
italic `Y`; the remap is gone and every output now agrees.

`katex-pagella.css` also pins `.katex` to `font-size: 1em`. KaTeX ships
`1.21em`, which compensates for Computer Modern sitting small on the body --
but the maths here is the same TeX Gyre Pagella as the running text (x-height
0.469em, cap-height 0.700em in both), so any scaling at all makes a formula the
wrong size against the paragraph around it. At 1.21em an inline formula's
x-height lands at 0.567em against the page's 0.469em, which is what made maths
stand proud of the line on the reading pages. `unsw-theme.scss` has carried the
same rule for the decks since before Pagella; it is redundant now but harmless.

KaTeX also draws `\hat` and `\tilde` with the ASCII circumflex and tilde,
which in Computer Modern are accent-shaped but in a text face are not: Pagella's
asciitilde is a swung dash sitting near the baseline, so `\tilde{y}` landed
inside the letter. Those two slots are rebuilt from Pagella's combining accents,
shifted to sit on their own advance. The macron, dot and arrow slots already
hold real accents and are untouched.

Rebuild the WOFF2 files from a TeX Live installation with:

```sh
uv run --with fonttools --with brotli python \
  scripts/build_pagella_fonts.py \
  "$(kpsewhich texgyrepagella-math.otf)" \
  katex-pagella/fonts
```

KaTeX sizes every box from a built-in metrics table compiled from Computer
Modern, so substituting the glyphs alone left the layout measured for the wrong
font -- most visibly the italic correction, which KaTeX emits as a
`margin-right`, putting a gap after every italic letter (`\mathrm{Var}(X)` set
as "Var(X )"). `build_pagella_metrics.py` generates the matching Pagella
metrics from the same .otf and feeds them to `katex.__setFontMetrics`; the
course includes the result as `katex-pagella/pagella-metrics.html`. Rebuild it
alongside the fonts:

```sh
uv run --with fonttools --with brotli python \
  scripts/build_pagella_metrics.py \
  "$(kpsewhich texgyrepagella-math.otf)" \
  path/to/katex.min.js \
  katex-pagella/pagella-metrics.html
```

The metrics are read out of the same `katex.min.js` the decks load, and supplying
a table replaces it wholesale, so regenerate after a KaTeX upgrade. That file is
now `assets/katex/katex.min.js` -- pass it as the `path/to/katex.min.js`
argument above.

## Self-hosted KaTeX

`assets/katex/` holds KaTeX **0.18.7**, vendored so the decks stop tracking
jsDelivr's `@latest`, which the metrics table above is pinned against. Refresh
it with:

```sh
npm pack katex@<version> && tar xf katex-<version>.tgz
cp package/dist/katex.min.{js,css} assets/katex/
cp package/dist/fonts/*.woff2 assets/katex/fonts/
```

Only the woff2 faces are kept; `katex.min.css` also lists woff and ttf, which no
current browser asks for. Regenerate `pagella-metrics.html` after any bump, and
re-check `tests/math-accents.spec.js`'s snapshot.

`_quarto.yml` points KaTeX at `../assets/katex/`, written into each page
verbatim, so it only resolves one directory down -- true of every page that
carries maths (`Lectures/`, `Tutorials/`, `Preliminaries/`) but not of a
top-level one.

