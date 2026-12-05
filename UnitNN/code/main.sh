'''
Code to run submodules in the UnitNN package
Assuming running this from the root of the UnitNN package, i.e. in the UnitNN directory
'''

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

# day 3
python3 UnitNN/code/day03/day03_fungi.py