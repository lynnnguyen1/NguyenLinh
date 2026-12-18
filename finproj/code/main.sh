# script to run all code in the final project

# 1. to get data: 
Rscript /Users/l233n428/Desktop/classes/Fall_26/NguyenLinh/finproj/code/00_getdata.py

# 2: clean up the clinical results and take a quick look at data
Rscript /Users/l233n428/Desktop/classes/Fall_26/NguyenLinh/finproj/code/01_descriptive.R

# 3: CART, random forest and AdaBoost on laboratory data
Rscript /Users/l233n428/Desktop/classes/Fall_26/NguyenLinh/finproj/code/02_CART.R

# 4: Xception fine tuning and features extraction from images
python3 /Users/l233n428/Desktop/classes/Fall_26/NguyenLinh/finproj/code/03_images.py

# supplemental code: 
supplemental_code.py: supplemental code for running fine-tuning 
supplemental_image.py: code for preprocessing images and functions for extracting features

