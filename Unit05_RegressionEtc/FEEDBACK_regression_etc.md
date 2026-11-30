# Feedback on the Regression trees etc. assignment

Any comments inserted directly into your files are marked `#CLAUDE>>` (written by
Claude, an AI) or `#DAN>>` (written by Dan). Find them all by searching for `>>`;
`grep -rn '>>' .` lists every one. They are ordinary code comments, so your code
runs exactly as it did before. Claude's comments carry no grade and Claude does
not grade; any grade for this assignment comes from Dan, at the end of his
section below.

## Claude Feedback

**Running it.** Dan asked me to run every submission from a fresh copy and time it.
`MyRegressionTrees.R` ran unmodified, first time, in **29 minutes** on a machine that was heavily
loaded by other runs at the time (the honest number is probably about half that); the time is the
500-tree forest refitted in each of ten folds, which is the method, not a mistake. `Caret.R` ran
unmodified for **51 minutes** and was still inside the first `krlsPoly` fit when I gave up. That is
also the method: KRLS builds and inverts a kernel matrix the size of the training set, so its cost
grows with the cube of the number of rows, and you give it 2,800 rows twenty times (four tuning
combinations, five folds). Your own comment saw this coming. Subsampling to a few hundred rows for
that one model, or choosing a model that scales, would make the script finish in minutes; nothing
else in it is slow. Everything before `krlsPoly` reproduced your numbers, with one exception that is
good news: the random-forest cv rmse came out as 0.21, not the 2.7 in your comment.

**What went well.** Your own data, cleaned in a separate script with a source note; a cross
validation function that takes a fitting function, so every model is cross-validated the same way;
the forest's variable importance read against the biology; the baseline comparison reasoned through;
and in part 2 a seed before every `train()` so the folds are shared, a bigger grid judged against the
SD, and one model scored once on the test rows with the test-vs-cv comparison written down.

**Worth working on.**
- `minsplit = 1` makes rpart refuse to split, so your "full" tree is the root node (rmse 0.52 is the
  sd of the response) and every bagged tree in part 2 is a root too (oob rmse 0.588 is the sd of
  range size). `minsplit = 2` fixes both, and the overfitting answers change.
- The Day 1 random-forest cv uses `log10_range_size` as the response, copied from part 2, so the
  2.77 it prints compares predictions of one variable with observations of another. The 2.7 in
  part 2 is the same thing in reverse: the Day 1 `cv_rmse` was still in your workspace. Restart R
  before a run, or `rm(list = ls())` at the top.
- The test plot is built from `train_set` and `default_prediction`, so `test_rf_plot.png` is the
  validation plot again.
- In part 2 the old models (rf, bagging) are cross-validated outside caret with different folds, so
  the table compares only three models. Put `"rf"` and `"treebag"` in `model_names` and the loop does
  all five on one set of folds.
- The tuning lengths are backwards (fewest for the model with the most parameters), and `preprocess`
  needs a capital P or caret ignores it.

## Dan Feedback

Your code revealed a bug in rpart, actually. See lines 109-119 of MyRegressionTrees.R.
I should have more clearly pointed this bug out, but I did not really realize it existed!
I've now updated my class materials so next time I teach this it'll be pointed out. 
The upshot for your code is, lines 117-119 are not producing the full tree that you 
intended them to produce, instead they are producing the root tree!

Claude has also pointed out a number of other sloppy errors which seem to have ended up 
affecting your results pretty seriously. Unfortuntely it is possible for small-seeming
errors to completely change things - it is worth you tracking these down and understanding
them. 

Grade: S