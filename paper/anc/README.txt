Haly.ID score replay
Vedika Pandey and Varun Pandey
Does Better Localisation Change Which Orchard Images a Pest Detector Flags?

Run python3 replay.py from this directory with Python 3.10 or later and NumPy.
No network, image archive or model weights are needed. The program first prints
39 rows of scores, then compares flags on the two fixed panels and counts flags
across both full negative collections. The file expected.txt contains an example
run. AP is on a 0-100 scale. Compare the unrounded group means before rounding
the displayed value to the precision used in the article.

Primary data
* reference.csv gives 214 supplied appearances on 147 test photographs. Frame
  IDs follow the lexical order of positive test filenames within each year.
  Indices within an image follow row order. Dates are calendar dates.
* predictions2022.csv and predictions2023.csv contain 101,054 merged detections.
  Each row holds a frame, method, score and rectangle. All coordinates in the
  prediction and reference files are left, top, width, height in pixels, relative
  to the upper left of a 5184 by 3888 photograph. A missing prediction list is
  empty. The frozen and regression results are from the recovered source run
  and its updates. Partial predictions are the original saved outputs.
* factors.csv records the two scale factors for each calibration rule and draw.
  The replay applies these values to frozen predictions after merging. It does
  not refit the factors. A blank count means that the rule uses label medians.
* panel.csv gives retained box counts at confidence 0.50 per sampled nominal
  negative. These are a subset of the photographs represented by maxima.csv.
  The latter has a date and maximum score for each of 820 eligible photographs.
  Do not add the panel totals to the archive totals.
* split.csv gives hashes of original positive JPEGs, role, date, annotations
  and membership of the original ten-photo draws. The conflict row is excluded.

Interpreting the output
* frozen is the original epoch-38 detector. ratio uses label medians, paired
  uses matched width and height ratios, box updates regression and partial
  freezes the first ten layers. Suffixes 42-44 identify draws. For Table 1
  average the three rows for each method per test subset. omit20 excludes
  20 September 2023. For Table 2 use 2023 partial runs individually.
* m50 and m75 count matched references at fixed confidence 0.50. flags counts
  opened frames. correct_frames requires a match at IoU 0.50. coverage counts
  all references in opened positives. opened and cleared are changes relative
  to the frozen set. gained_new counts gains on newly flagged frames.
  Prior-flag gains equal gained minus gained_new. strict_previously_matched
  counts new IoU 0.75 matches already matched by the baseline at IoU 0.50.
* Reference counts refer to appearances. A flagged nominal negative has no
  supplied boxes and could still contain a target.

Other tables contain saved summaries for inspection. They are not raw training
logs. In those tables size_head is box regression, class_head is classification,
freeze10 is partial tuning, full is full tuning, label_ratio is the ratio of
label medians and matched_ratio is paired resizing.
* archived_uav gives the original budget series and original label-only control.
* refit_runs and refit_discovery describe the seed-43 refit by training arm
  and changes to matched identities. early_refit_runs, by_visit and visit_means
  give its later-date comparisons. early_original_runs covers the original
  source model under the early calibration design. draw_census gives the finite
  population of early calibration sets. sequence_scores gives first and last
  views, with anchor60 the rule used in the paper.
* original_parity, negative_summary, original_weight_changes and queue_audit
  summarise the prediction checks, branch changes and fixed-panel comparisons.
* baseline_workload gives the threshold sweep. review_by_date and review_summary
  describe retrospective daily review budgets for the frozen detector.

Data credit
L. Almstedt, F. Betti Sorbelli, P. Das, D. Niederprüm, L. Palazzetti,
C. M. Pinotti and L. Wolf, Haly.ID v8, https://doi.org/10.5281/zenodo.20431348
CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
Changes include date grouping, pixel conversion, local identifiers, evaluation
outputs and aggregation. The first figure shows a crop of 2023-001 with
overlaid boxes. No masked reviewer IDs or reviewer assessments are included.
