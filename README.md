# Linear Transformations: what a 2 × 2 matrix does to the plane — M3 Animation Video

**Concept:** Linear transformations (Linear Algebra topic bank)
**Student:** Abhigyan Ganguly · URN E25B070619
**Video:** `LinearTransformations_Video.mp4` (1920×1080, 16:9, 30 fps, about 5 minutes)

**Learning objective:** By the end of this video, the viewer will be able to read a 2 × 2 linear
transformation from its matrix (its columns are where î and ĵ land), compute where any vector lands,
and explain how the determinant measures the change in area and orientation.

## Repository contents

| Path | What it is |
|---|---|
| `LinearTransformations_Video.mp4` | Final video |
| `Storyboard.pdf` | 6-scene storyboard: purpose, visual plan, maths, narration and stills for each scene |
| `Script_with_timestamps.pdf` | Voice-over script with the exact time each line starts |
| `Code/scenes.py` | All Manim scenes (one class per scene) |
| `Code/narration.py` | Narration script, split into cues |
| `Code/timing.py` | Gives each cue a time slot so the visuals line up with the narration |
| `Code/config.py` | Student name and URN shown on the opening and closing frames |
| `Code/build_video.py` | Renders every scene at 1080p and joins them into the MP4 |
| `Code/make_docs.py` | Builds `Storyboard.pdf` and `Script_with_timestamps.pdf` from the render |
| `Code/verify_math.py` | Checks every number shown in the video |
| `Code/requirements.txt` | Python packages |

## The example used

```
A = | 2  -1 |      T(î) = (2, 1)   (column 1)
    | 1   1 |      T(ĵ) = (-1, 1)  (column 2)

v = (1, 2):   A v = 1·(2, 1) + 2·(-1, 1) = (2, 1) + (-2, 2) = (0, 3)
              row by row: 2(1) + (-1)(2) = 0,   1(1) + 1(2) = 3
              |v| = √5 ≈ 2.24,  |A v| = 3

det A = (2)(1) - (-1)(1) = 3   → every area is multiplied by 3; positive, so orientation is kept
```

Gallery: rotation by 90° `[[0,-1],[1,0]]` (det 1), shear `[[1,1],[0,1]]` (det 1),
reflection `[[1,0],[0,-1]]` (det −1), projection `[[1,0],[0,0]]` (det 0).

## Video structure

| # | Scene (class) | Purpose |
|---|---|---|
| — | `S0_Title` | Opening frame: title, concept, name, URN |
| 1 | `S1_Hook` | A grid and a house shape are transformed; how can 4 numbers move the whole plane? |
| 2 | `S2_Concept` | Definition of a linear map, basis vectors î and ĵ, why T(v) = A v, learning objective |
| 3 | `S3_Intuition` | A acts on the grid; î and ĵ land on the columns; origin fixed, lines stay straight and parallel |
| 4 | `S4_Example` | Where v = (1, 2) lands: column picture, matrix product, change in length and direction |
| 5 | `S5_Determinant` | Unit square → parallelogram, det = area factor, sign = orientation; four classic examples |
| 6 | `S6_Summary` | Closing frame: 3 takeaways, references, music statement, AI disclosure |

Colour code: **green** î and its image · **red** ĵ and its image · **yellow** input v ·
**orange** output A v · **blue** the moving grid · **gold** area.

## How to rebuild

```bash
cd Code
pip install -r requirements.txt     # also needs LaTeX (texlive) + dvisvgm and ffmpeg
python verify_math.py               # all checks should pass
python build_video.py               # renders all scenes at 1080p → ../LinearTransformations_Video.mp4
python make_docs.py                 # rebuilds Storyboard.pdf and Script_with_timestamps.pdf
```

One scene only: `python build_video.py --scenes S4_Example`.
Quick low-quality preview: `manim -pql scenes.py S3_Intuition`.

### Adding the voice-over

The video ships with a silent audio track. Record your narration reading `Script_with_timestamps.pdf`
(play the video muted alongside), then add it:

```bash
ffmpeg -i LinearTransformations_Video.mp4 -i my_voice.m4a -map 0:v -map 1:a \
       -c:v copy -c:a aac -b:a 192k -shortest LinearTransformations_Video_final.mp4
```

Any video editor (Clipchamp, DaVinci Resolve, iMovie, CapCut) also works. If you speak faster or
slower overall, change `WORDS_PER_SEC` in `Code/timing.py` and re-render.

## How the code works (for the viva)

- **`Kit`** (in `scenes.py`) holds an origin and a unit length on screen. `Kit.grid()` builds a
  `NumberPlane` whose (0, 0) sits at that origin, `Kit.P(x, y)` converts plane coordinates to screen
  points, and `Kit.apply(M, ...)` returns `ApplyMatrix(M, ..., about_point=origin)`, which applies the
  matrix to every point of the grid (and any shape drawn on it) about the origin.
- **Vectors** are redrawn rather than matrix-transformed (`Transform(arrow, kit.vec(new_x, new_y))`),
  so their arrow tips are not sheared. Their new coordinates come straight from the columns of A.
- A faint copy of the original grid stays behind the moving grid, so the viewer can compare before
  and after.
- **The determinant scene** transforms the gold unit square together with the grid. It becomes the
  parallelogram on (2, 1) and (−1, 1), whose area is |det A| = 3.
- **Timing:** `timing.py` gives each narration cue a slot from its word count (about 150 words per
  minute). `Synced.cue(i)` waits until cue i's start time, and records the actual time to `build/cues/`,
  which `make_docs.py` uses for the timestamped script.

## References

- G. Strang, *Introduction to Linear Algebra*, 5th ed., Wellesley-Cambridge Press, 2016, Ch. 5 and 8.
- D. C. Lay, S. R. Lay, J. J. McDonald, *Linear Algebra and Its Applications*, 6th ed., Pearson, 2021, §1.8–1.9, §3.3.
- Grid-transformation visual style inspired by 3Blue1Brown, *Essence of Linear Algebra* (YouTube series).
- Manim Community Edition — https://www.manim.community

**Music:** none.
**AI disclosure:** the script, storyboard and animation code were drafted with Claude (Anthropic).
Narration is recorded by the student. All calculations were verified independently (`verify_math.py` and by hand).
