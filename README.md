# STARS* project page

Static page for "STARS*: Staged Agentic Robotic Disassembly System with a Self-Improving Frontier Model". It works when the folder is served as it is (GitHub Pages, `.nojekyll`). Nothing is loaded from other hosts.

`index.html` is generated. Edit the sources and rebuild:

```
python3 tools/build.py          # Python 3.9+, standard library only; also lists what is still a placeholder
python3 tools/build.py --check  # exit 1 when index.html is out of date
```

Preview: `python3 tools/serve.py`, then open http://127.0.0.1:8000. The server of Python itself cannot seek in videos.

- `assets/data/site.json`: organization name, title, authors, links, arXiv identifier. A link that is `null` is left out of the page, and the Citation section appears once the arXiv identifier is set.
- `assets/data/results.json`: the numbers of the table and the charts, as in the paper.
- `assets/data/boards.json`: the outlines of the marked parts on the six board photographs (960 x 720).
- `assets/data/text.json`: every sentence and caption of the page, each with the place in the paper from which it comes. Correct the text there. Numbers in double braces are filled from `results.json`.
- `assets/data/videos.json`: the five robot videos in `assets/video/`, with the segments of each clip (clip time, source time, speed, phase) and the moments of its key frames. `assets/video/*_end.webp` is the last frame of each clip. `assets/js/task.js` plays the five clips as one disassembly and drives the agentic loop of Fig. 1 beside them.
- `assets/video/film.mp4`: the film at the top of the page, with its poster `assets/video/film.webp` and its few lines of script beside it in `src/index.html`.
- `tools/figures.py`: the overview and the system figure, drawn as SVG, with the timeline of each animation. `assets/js/figures.js` plays the timelines and the board marks. `assets/js/main.js` moves the pinned figure: each step of `src/index.html` names the part of the drawing to show (`data-view`, SVG units) and of its timeline to play (`data-seg`, seconds). Without JavaScript, with reduced motion and in print the page shows the complete still figures.
- `src/index.html`: the order of the page. Figures are numbered in this order by `tools/build.py`. `assets/css/site.css`, `assets/js/main.js`: edited directly.

Two colour treatments wait for a choice: `python3 tools/build.py --palette paper` or `--palette blue`. Their colours stand at the top of `assets/css/palettes.css`. Without the option the page is built as before.

## Filling the placeholders

- **Figure photographs:** `assets/img/fig/` holds the photographs of the two drawings, `assets/img/frames/01.webp` to `48.webp` the key frames (640 x 480, row by row), and `assets/img/fig/keyframes.webp` the same frames as one sheet of 8 x 6, which the page shows below the videos.
- **Links:** set `links.paper`, `links.code`, and `arxiv_id` for the BibTeX entry.

## Font

All type is Times New Roman. It cannot be shipped, so `assets/fonts/roman-*.woff2` stand in where it is missing: Latin subsets (regular, bold, italic) of Liberation Serif 2.1.5, which has the same metrics, under the SIL Open Font License 1.1 (`assets/fonts/OFL.txt`). Because of the reserved font names the subsets are named "STARS Roman".
