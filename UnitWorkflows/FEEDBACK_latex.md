# Feedback on the Workflows and latex assignment

Any comments inserted directly into your files are marked `#CLAUDE>>` (written by
Claude, an AI) or `#DAN>>` (written by Dan). Find them all by searching for `>>`;
`grep -rn '>>' .` lists every one. They are ordinary code comments, so your code
runs exactly as it did before. Claude's comments carry no grade and Claude does
not grade; any grade for this assignment comes from Dan, at the end of his
section below.

## Claude Feedback

This assignment is a list of details, so this feedback is a list too: what I ran, what happened, what is in place, and what I did not find. It is meant as a factual record to work from, nothing more.

### Running it

I copied `UnitWorkflows` as you committed it into a scratch folder (your repo was not touched), set the committed `results` folder aside so the code had to make it, and worked there. The lars package was not on this machine; I installed it, which is expected.

**The code**

1. From the unit folder, `Rscript code/main.R` fitted the first model and then stopped at the first `saveRDS` with `cannot open compressed file './results/RMSE_lars2_train'`. Cause: nothing in the script creates the `results` folder.
2. Fix tried on the scratch copy: I made an empty `results` folder by hand. The script then ran to the end in 4 seconds and wrote seven files: the tuning figure, two csv tables and four R files. It printed test RMSE 0.462 and R2 0.233.
3. `NumericResults.tex` was not among the files written. No line in `main.R` writes it.

**The paper**

4. `writeup.tex` stopped with `File '../results/NumericResults.tex' not found`. Cause: item 3.
5. Fix tried: I copied your committed `NumericResults.tex` back into `results`. `writeup.tex` then compiled (2 pages) with no errors, and `SI.tex` compiled (1 page). The SI reference printed as "SI section 1".
6. `bibtex` reported errors because there is nothing for it to do: the paper has no `\cite`, no `\bibliography` and no `.bib` file.
7. One number in the committed macro file does not match the code. `\rsquaretune` is 0.019; the tuned model's R2 in `lars2_tuning_results.csv` is 0.247, and 0.019 is the `RsquaredSD` column of the same row. So the paper currently says the tuned R2 is 0.019. Similarly `\rsquaretrain` is 0.247, where `lars2_train.csv` from the same run gives 0.249. This is the kind of slip the code-written macro file is there to prevent.

### In place and working

- `data`, `code`, `results`, `paper` folders, with a csv in `data`.
- Data read from `data`; a figure, two csv tables and four R-format files saved to `results`.
- Two `.tex` files, main text and SI.
- Title, authors, affiliation; sections; ordinary text.
- A displayed equation.
- A reference from the main text to the SI through `xr`, which resolves.
- A figure imported from `results` by path, with a caption.
- Numbers in the text written as macros (`\rmsetrain`, `\rmsetest` and so on) and read with `\input`, so no number is typed into the `.tex` itself.

### Not found, or not working as the assignment describes

- A `main.R` with a header that only sources other scripts. `main.R` holds the whole analysis and there are no other scripts.
- Code that creates `results` (`dir.exists` / `dir.create`), and so a run that works on the first try from a fresh clone (item 1).
- Code that writes the numeric results as latex macros (items 3 and 7).
- At least one citation, a `.bib` file, and the bibliography (item 6).
- An automated reference to an equation. The equation uses `\[ ... \]`, which gives it no number.
- An automated reference to a section of the main text. The labels are there; no `\ref` uses them.
- An automated reference to the figure. The figure has a caption but no `\label`, and the text says "reported here:".
- Subsections.
- `results` is committed (nine files), along with the latex by-products. The workflow has the code produce `results`, so nothing there is committed.
- Two of the saved R files have no extension (`RMSE_lars2_train`, `RMSE_lars2_tuning`).
- Dan is listed as second author and the SI section is still titled "Main result reiterated"; both look carried over from the class example.

Each of these has a comment at the matching line in `main.R` or `writeup.tex` showing what the line would look like.

## Dan Feedback

This assignment is more detail-y and less conceptual than past ones, so I asked Claude to go through and check all the details and (hopefully helpfully) let you know when some thing was missing or not working. I know latex, for instance, can be fiddly, with opaque error messages, and sometimes it is nice to have someone tell you what is causing that error....

One of the points of the assignment is for you to learn to make a portable, reproducible workflow. That means I am supposed to be able to clone your repo and then: 1) read the readme and install any listed dependencies (which means they should all be listed!); 2) run your main.R in one shot with no debugging; and then 3) compile your latex in one shot with no debugging. So when any of that failed, it was marked down above what blocked the effort to reproduce the work. If you publish a reproduction repo with your paper and someone clones it and tries to run the code and it crashes, they probably don't try to debug it, they just complain and maybe reject your paper - so it is worth spending a bit of time learning how to wrestle with these things so it all works and reproduces. The detailed feedback from Claude above is intended to help you get to that point. 

That said, some of Claude's feedback is unreasonably fiddly, e.g., if it class you out for not having a figure in the main text when you had one in the SI; or blames you for not having a csv when you have a tsv. Just read the feedback and learn from it, ignoring the parts that are so fiddly only an AI would go there. 

But in your cvase it *does* look like there are several things you can learn by going though Claude's comments in detail.

Grade: S