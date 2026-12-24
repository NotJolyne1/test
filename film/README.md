# Claude, 2023 – 2026

A 78-second film. One object, a blinking text cursor, becomes every generation of Claude.

No stock, templates or generated footage: geometry, type, light and lens are computed by the code in this folder.

| File | Role |
|---|---|
| `engine.py` | renderer: each frame averages many full renders at jittered time, lens, pixel and light positions (real motion blur, depth of field, soft shadows) |
| `meshes.py` | bevelled 3D type built from font outlines; primitives |
| `lib.py`, `kicks.py` | tempo grid (165 BPM), measured hits, easing, camera paths |
| `act1.py` … `act6.py` | the scenes (`act5.py` is Opus 5.6 vs GPT-6.3 Astra, `act6.py` the song, the quotes and the credit) |
| `groove.py` | the beat engine: camera, time and transitions driven by the measured hits |
| `labels.py` | the headlines |
| `render.py` | shot list, chunked multi-process render, final mux |
| `SOURCES.md` | every number on screen and its source |

    pip install numpy scipy soundfile pillow moderngl fonttools uharfbuzz mapbox_earcut skia-pathops
    python3 render.py film.mp4 --audio song.wav                       # full quality
    python3 render.py draft.mp4 --scale .33 --n .4 --fps 15 --work d  # quick draft

Music: the track in the supplied video, trimmed before its end-card sound. Fonts: Newsreader, Inter Tight, JetBrains Mono, Instrument Sans (SIL OFL).
