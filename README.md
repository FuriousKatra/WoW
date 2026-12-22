# WoW — Water or wipe?

**Use water to clean and paper to dry.** After a bowel movement, a gentle bidet rinse followed by patting dry is my pick for everyday cleanliness. Dry toilet paper is a reasonable fallback. Neither method replaces handwashing.

[Watch the 37-second fold simulation (MP4)](water-or-wipe.mp4) · [Inspect all 672 comparisons (CSV)](coverage.csv)

| Question | Verdict | Why |
| --- | --- | --- |
| What removes residue better? | Water | A rinse can lift traces of stool without repeated rubbing. [Cleveland Clinic](https://health.clevelandclinic.org/is-using-a-bidet-healthy) |
| What transfers fewer microbes while wiping? | Rinse first | In a [32-person study](https://pubmed.ncbi.nlm.nih.gov/35100172/), the average count on the wiping glove was **89.5% lower** after rinsing. |
| What prevents more infections? | Unsettled | Glove counts aren't infection rates. A [three-year survey](https://pubmed.ncbi.nlm.nih.gov/29560836/) didn't establish protection. |
| What works without a clean spray or reliable water? | Paper | No fixture required. Wipe gently from front to back. |

Download [the illustrated comparison](index.html) and open it in any browser. It works offline and includes the study limitations, practical technique, and the three posts that inspired the question. “Wipe” means dry toilet paper, not wet wipes.

### Check the headline number

The researchers measured colony-forming units (CFU) on outer gloves after participants used paper **in both conditions**. From their published means:

```text
Paper alone:          39,499.3 CFU/glove
Bidet then paper:      4,146.9 CFU/glove
Relative reduction:   100 × (1 − 4,146.9 / 39,499.3) ≈ 89.5%
```

This is a comparison of averages, not the percentage of stool removed, the average individual improvement, or a result for water alone.

## What happens in the folds?

**A ridge can block a stream just as a valley can escape a wipe.** In the example below, only the spray angle changes. Percentages describe the length of a synthetic surface that each tool can reach directly, not the amount cleaned.

| Angle from vertical | Water | Paper |
| --- | ---: | ---: |
| 0° | 100% | 76% |
| 55° | 51% | 76% |

The example uses a groove 0.40 times as deep as the spacing between ridges (the pitch) and a paper tip radius of 0.20 pitch. The angles describe the drawing, not recommended settings for a bidet.

### How the model works

- **Fold:** Take a 2D slice across a repeating groove, with depth `y = d sin²(πx)` and unit pitch. Sample 1,000 positions and weight them by local arc length so steep walls count fairly.
- **Paper:** Approximate a fold of paper by a rigid rounded tip. A point is reachable if a circle tangent there on the air side doesn't intersect the rest of the surface. A smaller radius can enter tighter valleys. The cream band in the film traces the tip’s swept envelope.
- **Water:** Sweep parallel rays over the full pitch. Only the first surface hit by each ray counts. At angle `a` from vertical, a point is visible when `x − y tan(a)` exceeds every previous value along the profile. Vertical rays therefore reach the entire single-valued profile by construction, not because water is guaranteed to clean perfectly.

The grid crosses six depths (0.10–0.60 pitch in steps of 0.10), seven radii (0.05–0.35 pitch in steps of 0.05) and sixteen angles (0°–75° in steps of 5°). Water reached farther in **219** cases, paper in **222**, with **231** ties. Doubling the sample count changed no winner and shifted coverage by less than 0.11 percentage points.

These are deliberately varied settings, not measured anatomical dimensions or frequencies of use. Counting wins cannot rank real-world hygiene. The model excludes closed or overhanging folds, tissue and paper deformation, friction, absorption, pressure, runoff, adhesion and microbial transfer. It cannot predict what residue remains or whether someone gets sick. The everyday recommendation above draws on the separate human evidence and practical guidance.

### Reproduce the comparison

Use Python 3.12 with NumPy and Pillow. Rendering also needs FFmpeg with libx264 and Inter Display fonts at the Linux paths in [render.py](render.py).

```sh
python -m pip install numpy pillow
python model.py
python -m unittest test_model
python render.py
```

The three X references inspired the video format: [toilet splashback](https://x.com/noclipepe/status/2134341360639758490), [urinal design](https://x.com/TrungTPhan/status/2134471845542023216) and [the last drop](https://x.com/1kleos1/status/2135042435210445136). The graphics and soundtrack are generated locally.
