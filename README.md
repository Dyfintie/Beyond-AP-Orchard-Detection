# Does Better Localisation Change Which Orchard Images a Pest Detector Flags?

**Vedika Pandey and Varun Pandey** · Research manuscript · [Read the paper](HalyID.pdf) · [LaTeX source](paper/main.tex) · [Data dictionary](paper/anc/README.txt)

A scout opens a drone photograph when at least one detection reaches a confidence of 0.50. Can a detector improve its average precision while sending the scout exactly the same images?

We studied a tiled YOLO11n detector trained on 2022 imagery from one Italian pear orchard. Each update used ten labelled photographs from 2023. Results below average three overlapping draws, with one frozen baseline.

| Method | 2023 AP | 2022 AP | 2023 positives flagged out of 88 |
|---|---:|---:|---:|
| Frozen | 16.78 | 12.36 | 75 |
| Paired resizing | 31.07 | 7.37 | 75 |
| Box regression | 33.71 | 6.42 | 75 |
| Partial fine-tuning | 38.10 | 5.80 | 73.7 |

Key finding: Improved bounding-box localisation can substantially increase detection performance without changing which orchard photographs are flagged for human review.

AP averages ten IoU thresholds on positive images. Box regression preserved every flag on 147 positives and 138 nominal negatives in all three runs. Fixed class scores help explain this stability. The same eight reference annotations became matches at IoU 0.50 in each run, producing 24 gain events. Repeated views may show the same insect.

Partial fine-tuning changed review decisions. One run added eight flags and cleared seven on a 75-image nominal-negative panel. A nominal negative may still contain an insect. The experiment measures review decisions, and field accuracy and time savings remain open questions.

## Reproduce the primary scores

Use Python 3.10 or later with NumPy. Run from the repository root.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install numpy
.venv/bin/python -B paper/anc/replay.py > replay-output.txt
diff -u paper/anc/expected.txt replay-output.txt
```

The script scores 101,054 exported detections against 214 test annotations and compares panel decisions. No GPU or image download is needed. The remaining experiments are included as summary tables. See the [replay notes](paper/anc/README.txt) for interpretation and rounding.

## Compile the paper

With TeX Live and the supplied bibliography, run pdfLaTeX on main.tex from the paper directory. To rebuild the bibliography as well, use the following sequence.

```bash
cd paper
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

## Credits

[Haly.ID v8](https://doi.org/10.5281/zenodo.20431348) by Almstedt, Betti Sorbelli, Das, Niederprüm, Palazzetti, Pinotti and Wolf is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We converted coordinates, grouped dates, produced predictions and overlaid boxes on a crop. The unmodified [Springer LLNCS class and bibliography style](https://ctan.org/pkg/llncs) are distributed under CC BY 4.0. The manuscript describes the use of AI assistance.
