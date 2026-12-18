import os
from pathlib import Path
import re
import sys
import sklearn

os.environ["KERAS_BACKEND"] = "torch"  # Must come before importing Keras.

# keras
import keras
from keras import layers
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# for comparing different ways random forest 
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split


# initialization
project_dir = Path(__file__).resolve().parents[1]
data_dir = project_dir / "data"
image_dir = data_dir / "images" / "US_Pictures"
results_dir = project_dir / "results"

sys.path.insert(0, str(project_dir.parent / "finproj" / "code"))
from supplemental_code import plot_history
from supplemental_image import *

# resize 299 x 299 for xception
image_size = (299, 299)
batch_size = 16

# read in data
# also same processign as 02_CART
patients = pd.read_csv(data_dir / "clean_appendicitics.csv")
patients["Diagnosis"] = patients["Diagnosis"].str.strip().str.lower()
patients = patients[patients["Diagnosis"].isin(["appendicitis", "no appendicitis"])]
exclude = {"Diagnosis", "Management", "Severity", "US_Number", "Length_of_Stay"}
tabular_columns = [column for column in patients.columns if column not in exclude]

# get images that matched ids
images = find_images(set(patients["US_Number"]))
if not images:
    raise ValueError(f"No ultrasound images matched the patient IDs in {image_dir}")
image_patient_ids = {i for i, _ in images}
print(f"Found {len(images)} images from {len(image_patient_ids)} patients")
patients = patients[patients["US_Number"].isin(image_patient_ids)]


# before extracting features from images and fit in random forest as Dan reccomended
# let us try out the finetuning 

from sklearn.model_selection import train_test_split
keras.utils.set_random_seed(863)
# Use the same patient-level test split as the random forests
# train and test 
train, test = train_test_split(
    patients, test_size=0.25, stratify=patients["Diagnosis"], random_state=489)

# train and validation from within train set 
train, validation = train_test_split(
    train, test_size=0.2, stratify=train["Diagnosis"], random_state=123
)

x_train, y_train, _ = load_images(train, images)
x_val, y_val, _ = load_images(validation, images)

base_model = keras.applications.Xception(
    weights="imagenet",
    include_top=False,
    input_shape=(*image_size, 3),
)

# Freeze the pretrained layers and train a new classifier, as in day05_fungi.
base_model.trainable = False
model = keras.Sequential([
    keras.Input(shape=(*image_size, 3)),
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dropout(0.2),
    layers.Dense(units=2, activation="softmax"),
])
model.summary()

model.compile(
    loss="sparse_categorical_crossentropy",
    optimizer=keras.optimizers.Adam(),
    metrics=["accuracy"],
)

history = model.fit(
    x_train, y_train,
    batch_size=batch_size,
    epochs=6,
    validation_data=(x_val, y_val),
)

figure = plot_history(history)
figure.savefig(results_dir / "appendicitis_xception_history.png", dpi=300)
plt.close(figure)

# Average predictions across each test patient's ultrasound images.
del x_train, x_val
x_test, _, patient_ids = load_images(test, images)
probabilities = model.predict(x_test, batch_size=batch_size, verbose=0)[:, 1]
patient_probabilities = pd.Series(probabilities, index=patient_ids).groupby(level=0).mean()
predicted = test["US_Number"].map(patient_probabilities) >= 0.5
actual = test["Diagnosis"] == "appendicitis"
print(f"Xception patient-level test accuracy: {np.mean(predicted == actual):.4f}")

# extract info from images 
patient_features = extract_features(images)
image_columns = patient_features.columns.drop("US_Number").tolist()

# binding image features in the same intial df 
patients = patients.merge(patient_features, on="US_Number", validate="one_to_one")
print(f"Matched patients: {len(patients)}")
print(f"Tabular predictors: {len(tabular_columns)} | Image predictors: {len(image_columns)}")

results_dir.mkdir(parents=True, exist_ok=True)
patient_features.to_csv(results_dir / "appendicitis_xception_features.csv", index=False)
compare_forests(patients, tabular_columns, image_columns)


