#CLAUDE>> Lines tagged "#CLAUDE>>" were written by Claude (an AI); lines tagged
#CLAUDE>> "#DAN>>" were written by Dan. These are learning suggestions only.
'''
Code to run submodules in the UnitNN package
Assuming running this from the root of the UnitNN package, i.e. in the UnitNN directory
'''

#CLAUDE>> ISSUE: The ''' block above is Python, not shell: bash tries to run that text as a command
#CLAUDE>> and prints an error (use # lines). There is no folder called UnitN, so this cd fails too.
#CLAUDE>> Bash carries on after both, and the paths below start with UnitNN/, so the file works from
#CLAUDE>> the repo root but not from inside UnitNN, which is where the header says to run it.
cd UnitN/

# day 01: mnist, fungi
# we have code for mnist (simple) and fungi (more complex) datasets


# run mnist of day 01 - but no need to report though so just put it here
# python3 UnitNN/code/day01/day01_mnist.py

# preprocess fungi
python3 UnitNN/code/day01/day01_preprocess_fungi.py

# run fungi of day 01
python3 UnitNN/code/day01/day01_fungi.py

# day 2
python3 UnitNN/code/day02/day02_fungi.py

#CLAUDE>> NOTE: day03_mismatch_Ftrl.py and day05_fungi.py are never called (nor is the mnist script),
#CLAUDE>> so running this file does not remake misclassified_ftlr.png or the day 5 results that the
#CLAUDE>> paper uses. main should rebuild everything the paper reads.
# day 3
python3 UnitNN/code/day03/day03_fungi.py