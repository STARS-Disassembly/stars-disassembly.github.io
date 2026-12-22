# STARS* project page

Static page for "STARS*: Staged Agentic Robotic Disassembly System with a Self-Improving Frontier Model". It works when the folder is served as it is (GitHub Pages, `.nojekyll`). Nothing is loaded from other hosts.

`index.html` is generated. Edit the sources and rebuild:

```
python3 tools/build.py          # Python 3.9+, standard library only; also lists what is still a placeholder
python3 tools/build.py --check  # exit 1 when index.html is out of date
```

Preview: `python3 tools/serve.py`, then open http://127.0.0.1:8000. The server of Python itself cannot seek in videos.

- `assets/data/site.json`: organization name, title, authors, links, arXiv identifier. A link that is `null` shows as not yet available. When `links.paper` is set, the button of the opening becomes "Read the paper".
- `assets/data/results.json`: the numbers of the table and the charts, as in the paper.
- `assets/data/boards.json`: the outlines of the marked parts on the six board photographs (960 x 720).
- `assets/data/paper.json`: the content of the paper in its order. The page reads Algorithm 1 from it.
- `assets/data/videos.json`: the five robot videos in `assets/video/`, with the segments of each clip (clip time, source time, speed, phase) and the moments of its key frames. `assets/video/*_end.webp` is the last frame of each clip. `assets/js/task.js` plays the five clips as one disassembly and drives the agentic loop of Fig. 1 beside them.
- `tools/figures.py`: the overview and the system figure, drawn as SVG, with the timeline of each animation. `assets/js/figures.js` plays the timelines and the board marks. `assets/js/main.js` is the scroll story: each step of `src/index.html` names the part of the drawing to show (`data-view`, SVG units) and of its timeline to play (`data-seg`, seconds). Without JavaScript, with reduced motion and in print the page shows the complete still figures.
- `src/index.html` and `src/abstract.txt`: the text of the page. `assets/css/site.css`, `assets/js/main.js`: edited directly.

## Filling the placeholders

- **Figure photographs:** `assets/img/fig/` holds the photographs of the two drawings, `assets/img/frames/01.webp` to `48.webp` the key frames (640 x 480, row by row), and `assets/img/fig/keyframes.webp` the same frames as one sheet of 8 x 6, which the page shows below the videos.
- **Links:** set `links.paper`, `links.code`, and `arxiv_id` for the BibTeX entry.

## Fonts

`assets/fonts/` holds Latin subsets under the SIL Open Font License 1.1 (https://openfontlicense.org). The copyright and licence notices are kept inside the files.

- `serif-*.woff2`: Source Serif Pro, Copyright 2014-2018 Adobe (http://www.adobe.com/), with Reserved Font Name "Source". Because of the reserved name, the subsets are named "STARS Serif".
- `text-var.woff2`: Source Sans 3, Copyright 2023 Adobe (http://www.adobe.com/), with Reserved Font Name "Source"; the subset is named "EoL Text".
- `mono-400.woff`: JetBrains Mono, Copyright 2020 The JetBrains Mono Project Authors.
- `font.css`: Anybody (headings) and Public Sans (text), SIL Open Font License 1.1, from the Taste Skill font set, licence in `OFL.txt`. The serif is used only inside the two drawings.
