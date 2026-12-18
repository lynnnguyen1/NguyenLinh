# Feedback on the Neural networks assignment

Any comments inserted directly into your files are marked `#CLAUDE>>` (written by
Claude, an AI) or `#DAN>>` (written by Dan). Find them all by searching for `>>`;
`grep -rn '>>' .` lists every one. They are ordinary code comments, so your code
runs exactly as it did before. Claude's comments carry no grade and Claude does
not grade; any grade for this assignment comes from Dan, at the end of his
section below.

## Claude Feedback

This is a factual record of what is in the folder, set against what the assignment asks
for; it is meant as a list to work from, nothing more.

### Would it run

The code was not run here (these networks take too long), so this section comes from
reading it. Line numbers are those of the files on this feedback branch. The write-up was
compiled for real.

Reading `code/main.sh`: started from the repo root, with the DeFungi images unpacked into
`UnitNN/data/fungi/`, it would print two error messages and then run the preprocessing,
day 1, day 2 and day 3 scripts through to the end. Started from inside `UnitNN`, as its
header says, none of the scripts would be found. In run order:

1. `main.sh`, lines 3-6: the `'''` block is Python, so bash reports "command not found".
   Change those lines to `#` comments.
2. `main.sh`, line 12, `cd UnitN/`: no such folder. Remove the line, or make the paths
   below it relative to `UnitNN` (`code/day01/...`) so the header is true.
3. The data folder is ignored by git (sensible, it is large), so a new user needs one
   sentence saying where to unpack the download: `UnitNN/data/fungi/H1`, `H2`, and so on.
4. `main.sh` never calls `day03_mismatch_Ftrl.py` or `day05_fungi.py`, so the FTRL error
   figure and all day 5 results are not rebuilt. Add both calls at the end.
5. `day05_fungi.py`: `res_dir.mkdir(...)` (line 92) comes after `figure.savefig` (line 81).
   It works in your clone because `results/day05_fungi` is committed; move the `mkdir` up
   beside the definition of `res_dir`.

`paper/writeup.tex` compiles cleanly with `pdflatex`: no errors, 7 pages, every figure and
every macro from `results/NumericResults.tex` resolves.

### In place and working

- `code`, `results` and `paper` folders, a `main` script, one script per day, shared
  helpers in `supplemental_code.py`, and a `requirements.txt`.
- Simple dataset (MNIST) and a complex one (DeFungi, five classes, 7,379 training and
  1,734 test images), with the source and link recorded.
- Preprocessing that resizes, rescales to [0,1], and splits by specimen so that photos of
  one specimen never sit on both sides.
- Day 1 dense network with history plot and test evaluation; day 2 with two alternative
  dense networks; days 3-4 with two ReLU CNNs and a GELU CNN under three optimizers,
  trained models saved; day 5 with a frozen VGG19 base and a new classifier.
- A write-up that takes its numbers from macros and its figures from `results`, with
  methods, tables, training curves, two error figures and a conclusion.

### Not found, or not working as the assignment describes

- The error displays show image, true class and predicted class, but not the predicted
  probabilities.
- Both error displays are for the weakest model of their day (dense model 2, and the FTRL
  CNN), not the best one.
- No statement of how much room for improvement there is.
- The Day 1 paragraph of the write-up is one line; the day 1 results and `history1.png`
  exist but are not used.
- `NumericResults.tex` is typed by hand from the logs, not written by the code.
- In `day05_fungi.py`, `x_test` is not rescaled or passed through `preprocess_input` the
  way `x_train` is, so the VGG19 test accuracy is not a fair measurement yet.
- Some notes in the code and text disagree with the logs (model 2's pasted numbers, the
  VGG19 "peak", "VGG16" in the conclusion).

### The main thing to look at

With five classes, guessing gives about 20%. Three of your models score below that on the
test set (9.05%, 12.51%, 18.80%) while reaching 49-68% on the training data, and three
others land on exactly 48.33%. Both patterns are what a network produces when it answers
the same class for every image. Counting the predictions per class
(`np.bincount(predictions)`) next to the true counts (`np.bincount(y_test)`) for each
model would show this in one line, and would tell you which results in the tables are
real comparisons between models. After that, the day 5 fix to `x_test` is the single
change most likely to move a number.

## Dan Feedback

Some things are missing and some likely problems (the models, at least some of them, may have been no better than chance). There is plenty of room for you learn and imporve by sifting through the comment above. But a very thorough job for a final assignment when people were generally struggling to finish the course strong. 

Grade: S