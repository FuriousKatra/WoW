# WoW — Water or wipe?

**A bidet rinse or dry toilet paper after a bowel movement?** We compared how each reaches into a fold, then checked what researchers actually found on the hand doing the wiping.

[![WoW — Water or Wipe? The orange radial fold illustration from the opening scene](media/cover.png)](https://api.capy.ai/pr-assets/v_WUkeZgPsG2BRJBcRnENLFIivNkh22ju1YCSVCgQsLR4.mp4)

## Watch the film

**[Play with sound in HD](https://api.capy.ai/pr-assets/v_WUkeZgPsG2BRJBcRnENLFIivNkh22ju1YCSVCgQsLR4.mp4)** · [Download MP4](water-or-wipe.mp4?raw=true) · 53 seconds

[![Silent film: how a bidet and paper reach into folds, the three spray angles and the glove study. Click to play with sound.](media/preview.webp)](https://api.capy.ai/pr-assets/v_WUkeZgPsG2BRJBcRnENLFIivNkh22ju1YCSVCgQsLR4.mp4)

[Offline report](index.html) · [672 comparisons](coverage.csv) · [Study data](data/glove-study.csv) · [Reproduce the results](#reproduce-the-results)

## The verdict

**For everyday cleaning, rinse gently with a bidet, then pat dry with paper.** A rinse can lift residue with less rubbing. In a small human study, rinsing before wiping also reduced the average microbial count on the wiping glove by **89.5%**. Dry paper is a reasonable fallback. Wash your hands with soap either way.

If the whole question were which tool can reach farther into a fold, there would be no single winner. A rounded wipe can bridge a valley. Tilt the spray far enough and the ridge itself shields the valley. We can show both outcomes without changing the fold.

| Question | Finding | Basis |
| --- | --- | --- |
| What reaches more of a deep groove? | In the featured example, water at 0° and paper at 55°. | [Direct reach](#one-fold-two-outcomes) |
| What happens across the full grid? | Water farther in 219 cases, paper farther in 222, equal in 231. | [Parameter sweep](#all-672-comparisons) |
| Would a finer model change that result? | No outcome changed at twice the resolution. One near-tie flipped at half resolution. | [Numerical checks](#how-stable-are-the-results) |
| What transfers fewer microbes to the wiping glove? | Bidet then paper: 4,146.9 versus 39,499.3 mean CFU per glove. | [Human study](#what-reached-the-wiping-glove) |
| Which prevents more infections? | The evidence here doesn't establish a winner. | [Health outcomes](#what-the-study-does-not-settle) |

**Contents:** [Background](#why-folds-matter) · [Methods](#the-model) · [Results](#one-fold-two-outcomes) · [Sensitivity](#how-stable-are-the-results) · [Human evidence](#what-reached-the-wiping-glove) · [Practical guidance](#the-everyday-routine) · [Reproduction](#reproduce-the-results) · [FAQ](#faq) · [Sources](#sources)

## Why folds matter

Imagine running a folded tissue across a corrugated surface. The paper touches the ridges first. If the tissue cannot bend tightly enough, it passes over part of the groove. Now shine a flashlight on that same surface. From directly overhead, every point is visible. From the side, a ridge casts a shadow.

WoW models the first problem as **contact** and the second as **line of sight**. The flashlight analogy is deliberate: we trace where a spray could hit directly. We do not simulate the water that runs down a wall after impact. This is a geometry experiment, not computational fluid dynamics.

![A surface diagram and the single repeating groove used in the calculation](media/slice.png)

*Figure 1. A slice across one synthetic fold. The red markers show the surface under study, not measured stool or bacteria. The opening symbol and mesh are illustrations, not anatomical scans.*

Three questions need different measurements:

1. **Reach:** What fraction of the surface can the tool touch directly? We calculate this below.
2. **Cleanliness:** How much residue remains after cleaning? The model does not measure removal.
3. **Hygiene:** How much microbial material transfers during wiping? A published human study measured this on gloves. Infection rates are a separate outcome.

## The model

### One repeating groove

Set the distance between adjacent ridges, or *pitch*, to one. Let $x$ run from 0 to 1 and take positive $y$ downward. A fold of depth $d$ has profile

$$y(x) = d\sin^2(\pi x).$$

The ridges are at $x=0$ and $x=1$. The bottom is at $x=0.5$. We sample 1,000 equally spaced positions per pitch, excluding the duplicated right endpoint. A value of $d=0.40$ means the depth is 40% of the pitch, **not** 0.40 mm.

| Input | Values used | Count |
| --- | --- | ---: |
| Depth / pitch | 0.10 to 0.60 in steps of 0.10 | 6 |
| Paper tip radius / pitch | 0.05 to 0.35 in steps of 0.05 | 7 |
| Spray angle from vertical | 0° to 75° in steps of 5° | 16 |
| **Combinations** | **6 × 7 × 16** | **672** |

The ranges are chosen to reveal changes in behavior. They are not estimates of anatomy, paper stiffness or how often people use particular spray angles.

### Dry paper: can a rounded tip fit?

Represent the leading edge of folded paper as a rigid circle of radius $r$. At each surface point, place its center one radius away on the air side along the surface normal:

$$C(x) = (x,y) + r\frac{(y',-1)}{\sqrt{1+(y')^2}}.$$

If any other sampled surface point falls inside that circle, the tip would collide with the fold before making that contact. Otherwise we count the point as reachable. The calculation wraps around the neighboring pitch. Only points within $2r$ horizontally can intersect the circle.

The cream band in the film traces the envelope of the rounded tip as it moves over the groove. The contact test supplies the score. A real wipe can compress, wrinkle, absorb and move skin. The radius represents a geometric constraint, not a brand or a number of plies.

### Bidet: which surface does a ray hit first?

Trace a family of parallel rays at angle $\theta$ from vertical. Each surface point projects back to a position on the line above the fold:

$$u(x) = x - y(x)\tan\theta.$$

A point gets a direct hit if its projected position exceeds every previous one along the profile. Otherwise an earlier part of the surface intercepts that ray. This test assumes the spray sweeps the full pitch. It excludes deflection, droplets, runoff and any second pass.

### Scoring both methods

Counting horizontal samples would underweight steep walls. We instead give each sample the arc-length weight $w_i=\sqrt{1+(y'_i)^2}$. Let $m_i$ be 1 for a reachable sample and 0 otherwise:

$$\text{reach} = 100\frac{\sum_i m_i w_i}{\sum_i w_i}.$$

The constant sample spacing cancels. A score of 100% means direct access to the full modeled curve. It does **not** mean 100% of residue came off.

## One fold, two outcomes

Hold depth at 0.40 and paper radius at 0.20. The paper reaches about three quarters of this fold. Now change only the spray angle.

| Direct spray, 0° | Oblique spray, 55° |
| :---: | :---: |
| ![The vertical spray reaches the valley while the paper bridges it](media/vertical.png) | ![The ridge shields part of the fold from the angled spray](media/angled.png) |
| Water **100.00%** vs paper **75.83%** | Water **51.27%** vs paper **75.83%** |

*Figure 2. The frame labels round to whole percentages. The table uses the unrounded [simulation output](coverage.csv). The angles describe the drawing, not bidet settings.*

| Angle | Water reach | Paper reach | Water minus paper |
| ---: | ---: | ---: | ---: |
| 0° | 100.00% | 75.83% | +24.17 pp |
| 30° | 100.00% | 75.83% | +24.17 pp |
| 40° | 81.85% | 75.83% | +6.02 pp |
| 45° | 65.89% | 75.83% | −9.94 pp |
| 55° | 51.27% | 75.83% | −24.56 pp |

At 0° the bidet reaches **over 31.5% more surface than paper** in this fold. Using the unrounded scores, the relative gain is `100 × (water / paper − 1) ≈ 31.87%`. The absolute gap is 24.17 percentage points. Both describe reach, not residue removal.

The first tested angle where paper reaches farther is **45°**. That isn't the angle where the shadow first appears. The spray can miss part of the groove and still reach more surface than paper.

![Six plots showing the decline in direct spray reach as the angle increases, compared with paper at a constant tip radius](media/angle-curves.png)

*Figure 3. Each panel holds the paper radius at 0.20 pitch. The dots represent the 16 tested angles. Deeper grooves start to cast shadows sooner. Connecting lines are visual guides.*

### Why highlight 30° for a handheld bidet?

At **00:23** the film turns the diagram upside down to show a handheld nozzle pointing upward. The blue line shows one representative spray path. The gold drops illustrate runoff falling straight down. The percentages still refer to the **full sweep** across the featured fold, not that one ray.

![Handheld spray at 0, 30 and 55 degrees compared with a vertical drip line](media/handheld.png)

| Angle from vertical | Direct reach at depth 0.40 | Hand position in the illustration |
| ---: | ---: | --- |
| 0° | 100% | A grip directly underneath the target could catch runoff. |
| **30°** | **100%** | The grip is off the drip line without losing direct reach. |
| 55° | 51% | The grip is clear, but the ridge blocks part of the spray. |

**30° is the best compromise of these three examples**, not a uniquely optimal angle. Other angles can also keep full reach. With a deeper fold of 0.60 pitch, even 30° produces a shadow. The model doesn't track falling material, splashes or the likelihood of hand contamination, and a fixed bidet has no handheld grip.

## All 672 comparisons

![Six matrices of 112 comparisons, with water in teal, paper in gold and equal reach in gray](media/grid.png)

*Figure 4. Each panel is a depth. Move right to tilt the spray, down to enlarge the paper tip. Each square reports which method reached more surface, not how much more.*

| Depth / pitch | Water farther | Paper farther | Equal | First tested angle favoring paper at radius 0.20 |
| ---: | ---: | ---: | ---: | ---: |
| 0.10 | 0 | 7 | 105 | 75° |
| 0.20 | 26 | 26 | 60 | 60° |
| 0.30 | 46 | 36 | 30 | 50° |
| 0.40 | 51 | 45 | 16 | 45° |
| 0.50 | 47 | 51 | 14 | 40° |
| 0.60 | 49 | 57 | 6 | 35° |
| **Total** | **219** | **222** | **231** | |

These are **672 comparisons, not 672 independent trials**. Each depth requires seven paper calculations and sixteen water calculations. We pair the results at that depth. Reusing the same values is appropriate for a parameter grid, but treating the rows as independent people would be misleading.

## How stable are the results?

### Change the angle range

The apparent three-case lead for paper vanishes if we choose a different range. The first and third rows below each contain 294 cases, using identical depths and paper radii.

| Spray angles | Water farther | Paper farther | Equal |
| --- | ---: | ---: | ---: |
| 0°–30° | **152** | 3 | 139 |
| 35°–40° | 33 | 19 | 32 |
| 45°–75° | 34 | **200** | 60 |

The angle range alone can reverse the ranking. Without a measured distribution of angles and fold shapes, the grid cannot supply real-world odds. [Download the angle breakdown](data/angle-bands.csv).

### Check the geometry independently

The largest positive slope is $\pi d$. A shadow cannot appear while the projected coordinate is increasing everywhere. From $u'=1-y'\tan\theta$, the threshold is

$$\theta_\text{shadow} = \arctan\left(\frac{1}{\pi d}\right).$$

At depth 0.40, that is **38.51°**. The last tested angle with full reach is 35° and the first with a shadow is 40°. [The test suite](test_results.py) checks the full-reach condition across the grid, not just this example.

For paper, the radius of curvature at the valley bottom is $1/(2\pi^2d)$. At depth 0.40 it is about **0.127 pitch**. The featured 0.20 tip is too broad to touch the bottom without intersecting its surroundings. A 0.05 tip fits in this example. [The valley test](test_model.py) checks both.

### Change the resolution

We repeated every comparison at three other resolutions. The numbers below are maximum absolute changes in percentage points relative to 1,000 samples per pitch.

| Samples | Paper | Water | Outcomes changed |
| ---: | ---: | ---: | ---: |
| 250 | 0.3942 | 0.4007 | 1 |
| 500 | 0.1314 | 0.1875 | 1 |
| 1,000 | baseline | baseline | — |
| 2,000 | 0.0657 | 0.1005 | 0 |

Both coarse grids flip the **same** close call: depth 0.50, radius 0.35, angle 60°. At 500 samples water leads by about 0.01 points. At 1,000 samples paper leads by about 0.09. A color change in the grid can represent a tiny difference. [Download the resolution check](data/resolution.csv).

These checks test numerical stability. They do not validate the shape of a human fold or the mechanics of washing.

## What reached the wiping glove?

At **00:39** the film leaves the simulation. The next numbers come from a [2022 study in the *Journal of Water and Health*](https://pubmed.ncbi.nlm.nih.gov/35100172/).

![Human study: the average count on the wiping glove was 89.5 percent lower with a rinse before paper](media/study.png)

*Figure 5. Published means, not model output. CFU means colony-forming units. [Transcribed aggregate data](data/glove-study.csv).*

Thirty-two nursing students wore two gloves on their dominant hand and used four layers of toilet paper. The researchers sampled the outer glove after wiping. Participants chose their bidet type, flow and washing time.

| Routine | Mean CFU per glove | Standard deviation |
| --- | ---: | ---: |
| Paper alone | 39,499.3 | 77,768.3 |
| Bidet then paper | 4,146.9 | 11,427.7 |

$$100 \times \left(1-\frac{4{,}146.9}{39{,}499.3}\right) = 89.5013\ldots\%.$$

**The mean count on the outer glove was 89.5% lower after rinsing first.** Both routines used paper. This is a ratio of group means, not the average of each participant's percentage change. It does not show that skin was 89.5% cleaner.

The standard deviations exceed the means, so individual measurements varied considerably. The authors report a Wilcoxon signed-rank test with *p* < 0.00001. We have the published summary values, not the participant-level pairs. We did not independently rerun that test or calculate a paired confidence interval.

### What the study does not settle

- **Skin cleanliness:** An earlier [experimental model study](https://pubmed.ncbi.nlm.nih.gov/29709985/) also found less transfer to gloves after a rinse. It used an artificial setup, so we keep it separate from the human results. Neither glove count directly measures what remained on skin.
- **Infections:** A [three-year Japanese web survey](https://pubmed.ncbi.nlm.nih.gov/29560836/) found no significant increase in new urogenital infections with habitual bidet use. That is different from showing prevention.
- **Irritation:** In that survey, men who used bidets habitually reported more new irritation around the anus (adjusted risk ratio 1.36, 95% CI 1.06–1.75). This association does not establish cause. More pressure or longer washing isn't necessarily better.

## The everyday routine

1. **Rinse gently.** Use a clean nozzle and clean water at a comfortable temperature and low pressure. Keep the spray external and direct runoff front to back, away from the genitals.
2. **Pat dry.** Blot with clean paper rather than scrubbing. If the spray stings, stop. If the nozzle looks dirty or the water supply is unreliable, use paper and wipe gently from front to back.
3. **Wash your hands.** Use soap and running water and scrub for at least 20 seconds.

This recommendation combines [clinical guidance on bidets](https://health.clevelandclinic.org/is-using-a-bidet-healthy), [gentle drying](https://health.clevelandclinic.org/do-hemorrhoids-itch), [CDC handwashing guidance](https://www.cdc.gov/clean-hands/about/) and the glove study. The simulation explains a possible mechanism. It does not test the whole routine.

## Limitations

The real surface is three-dimensional, may close over itself and moves under pressure. Our smooth periodic curve cannot represent those features. The model also leaves out water flow after impact, tissue deformation, paper absorption, friction, adhesion and multiple passes. It gives both tools a full sweep and gives every unit of surface length the same importance.

The next useful comparison would measure **residue remaining** on a compliant, folded test surface, using an inert washable marker. That would distinguish a tool that touches a spot from one that actually removes material. No such physical experiment was performed here.

## Reproduce the results

The numerical sweep runs without video tools. The complete build was tested on Linux with Python 3.12, NumPy 2.5.5 and Pillow 13.0.0.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python model.py
```

Run the tests **before** regenerating `coverage.csv` to compare the model with the committed results. The seven tests cover a flat surface, the valley, resolution, the published grid, the analytical shadow boundary, monotonicity and the study arithmetic.

For the figures and film, install FFmpeg with libx264 and AAC, plus Inter Display Medium and Bold at `/usr/share/fonts/opentype/inter/`. The renderer uses those exact font paths. The preview needs Pillow with animated WebP support.

```sh
python figures.py
python render.py
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames water-or-wipe.mp4
```

Expected film: **1920 × 1080, 24 fps, 1,272 frames, 53 seconds**, H.264 video and AAC audio. Images and soft audio cues are generated locally. No external footage or audio is needed to rebuild it.

| File | Purpose |
| --- | --- |
| [model.py](model.py) | Profile, contact test, ray visibility, arc-length weighting and grid |
| [coverage.csv](coverage.csv) | One row per depth, radius and angle; final columns are percentages, not fractions |
| [figures.py](figures.py) | Resolution runs, angle summaries, plots, film stills and animated preview |
| [render.py](render.py) | Original animation, handheld illustration, human-study chart, soft tones and MP4 export |
| [data/glove-study.csv](data/glove-study.csv) | Published aggregate values with the PubMed identifier; no personal data |
| [test_model.py](test_model.py) and [test_results.py](test_results.py) | Numerical and publication checks |
| [index.html](index.html) | Standalone, offline reading version of the hygiene comparison |

## FAQ

**If paper won three more cases, why recommend a bidet?** The count reflects the selected angles. It measures contact, not removal or transfer. The practical case for rinsing comes from separate evidence.

**Is 55° a bad bidet setting?** It is an angle in a diagram, measured from vertical relative to a synthetic groove. It cannot be translated into a nozzle setting for a person.

**Did the study compare water alone with paper alone?** No. It compared paper alone with rinsing before using paper. It did not isolate patting dry from wiping.

**What about wet wipes, price or environmental impact?** “Wipe” means dry toilet paper here. We did not compare wipes, water consumption, manufacturing, cost or lifecycle emissions.

**Can I inspect the result without Python?** Yes. Open the [CSV](coverage.csv) in a spreadsheet and filter `depth_pitch` to 0.4 and `radius_pitch` to 0.2. Sort `degrees_from_vertical` ascending. Compare `paper_pct` with `water_pct` between 40° and 45°.

## Sources

1. [Microbial contamination of hands with or without the use of bidet toilets after defecation](https://pubmed.ncbi.nlm.nih.gov/35100172/). *Journal of Water and Health*, 2022. [Publisher's article](https://iwaponline.com/jwh/article/20/1/271/86148/Microbial-contamination-of-hands-with-or-without).
2. [The use of electric toilet seats with water spray is efficacious in maintaining hand hygiene in experimental model](https://pubmed.ncbi.nlm.nih.gov/29709985/). Experimental comparison, 2018.
3. [Relationship between bidet toilet use and haemorrhoids and urogenital infections: a 3-year follow-up web survey](https://pubmed.ncbi.nlm.nih.gov/29560836/). Observational follow-up, 2018.
4. Cleveland Clinic: [Bidet use and safety](https://health.clevelandclinic.org/is-using-a-bidet-healthy) and [care for irritated skin](https://health.clevelandclinic.org/do-hemorrhoids-itch).
5. CDC: [About handwashing](https://www.cdc.gov/clean-hands/about/).

**Inspiration.** [Poseidon's Kiss](https://github.com/noclipepe/poseidons-kiss) inspired the research presentation. The short-film references were [toilet splashback](https://x.com/noclipepe/status/2134341360639758490), [urinal design](https://x.com/TrungTPhan/status/2134471845542023216) and [the last drop](https://x.com/1kleos1/status/2135042435210445136). They are not sources for the hygiene findings.
