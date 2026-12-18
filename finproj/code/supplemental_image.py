# Transfer learning variant 3: Xception feature extraction + random forest.

import os
from pathlib import Path
import re
import sys

# os.environ["KERAS_BACKEND"] = "torch"  # Must come before importing Keras.

import keras
from keras import layers
# import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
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

# resize 299 x 299 for xception
image_size = (299, 299)
batch_size = 16

# since file names are classifications of images, we gonna process that a little bit
def find_images(patient_ids):
    # Filenames begin with US_Number followed by the image number (e.g. 100.1).
    images = []
    for path in sorted(image_dir.iterdir()):
        if path.suffix.lower() not in {".bmp", ".png", ".jpg", ".jpeg"}:
            continue
        match = re.match(r"^(\d+)\.", path.name)
        if match and int(match.group(1)) in patient_ids:
            images.append((int(match.group(1)), path))
    return images

# to extract features from images 
def extract_features(images):
    # Keep the pretrained convolutional layers and remove the top layer
    base_model = keras.applications.Xception( # we get xception
        weights="imagenet",
        include_top=False,
        input_shape=(*image_size, 3),)
    base_model.trainable = False
    model = keras.Sequential([
        keras.Input(shape=(*image_size, 3)),
        base_model,
        layers.GlobalAveragePooling2D(),
    ])

    # credit to codex for this feature extraction 
    features = []
    for start in range(0, len(images), batch_size):
        batch = images[start:start + batch_size]
        # Keep the whole ultrasound image. Only resize, convert to RGB, and
        # scale the pixel values to the range expected by pretrained Xception.
        x = np.stack([
            keras.utils.img_to_array(keras.utils.load_img(
                path, target_size=image_size, color_mode="rgb"
            ))
            for _, path in batch
        ])
        x = keras.applications.xception.preprocess_input(x)
        features.append(model.predict(x, verbose=0))
        print(f"Extracted {min(start + batch_size, len(images))}/{len(images)} images",
              flush=True)

    features = np.concatenate(features, axis=0)
    image_features = pd.DataFrame(
        features, columns=[f"Xception_{i + 1}" for i in range(features.shape[1])]
    )
    image_features.insert(0, "US_Number", [patient_id for patient_id, _ in images])

    # Some patients have multiple ultrasound images 
    # average the 2048-vectors over each patient's images
    return image_features.groupby("US_Number", as_index=False).mean()

# so we separate into two models - one random forest on clinical data
# one random forst on features from images
def compare_forests(patients, tabular_columns, image_columns):
    diagnoses = ["no appendicitis", "appendicitis"]
    train, test = train_test_split(
        patients, test_size=0.25, stratify=patients["Diagnosis"], random_state=489)
    print(f"Training patients: {len(train)} | Test patients: {len(test)}")

    # train test of clinical
    x_train_tabular = pd.get_dummies(train[tabular_columns], dtype=float)
    x_test_tabular =pd.get_dummies(test[tabular_columns], dtype=float)
    # x_test_tabular = x_test_tabular.reindex(columns=x_train_tabular.columns, fill_value=0)

    # on images
    x_train_image = train[image_columns]
    x_test_image = test[image_columns]

    predictor_sets = {
        "Tabular only": (x_train_tabular, x_test_tabular),
        "Image only": (x_train_image, x_test_image),
        "Combined": (
            pd.concat([x_train_tabular, x_train_image], axis=1),
            pd.concat([x_test_tabular, x_test_image], axis=1),),
    }
    results = []
    for name, (x_train, x_test) in predictor_sets.items():
        forest = RandomForestClassifier(n_estimators=500, random_state=123, n_jobs=-1) 

        # check forest performance
        forest.fit(x_train, train["Diagnosis"]) # on train 
        predicted = forest.predict(x_test) # on test set 
        confusion = confusion_matrix(test["Diagnosis"], predicted, labels=diagnoses)
        tn, fp, fn, tp = confusion.ravel()
        results.append({
            "Model": name,
            "Accuracy": (tn + tp) / confusion.sum(),
            "Sensitivity": tp / (tp + fn),
            "Specificity": tn / (tn + fp),
        })
        print(f"\n{name} test confusion matrix")
        print(pd.DataFrame(confusion, index=diagnoses, columns=diagnoses))

    results = pd.DataFrame(results)
    print("\nTest-set metrics (proportions)")
    print(results.to_string(index=False))
    results.to_csv(results_dir / "appendicitis_image_metrics.csv", index=False)


# def train_xception(images, patients):
#     from sklearn.model_selection import train_test_split

#     keras.utils.set_random_seed(123)
#     # Use the same patient-level test split as the random forests.
#     train, test = train_test_split(
#         patients, test_size=0.25, stratify=patients["Diagnosis"], random_state=489
#     )
#     train, validation = train_test_split(
#         train, test_size=0.2, stratify=train["Diagnosis"], random_state=123
#     )

# load images with corresponding patient and diagnose
# have this thanks to codex
def load_images(group, images):
    labels = group.set_index("US_Number")["Diagnosis"].map({
        "no appendicitis": 0, "appendicitis": 1,
    })
    matched = [(i, path) for i, path in images if i in labels.index]
    patient_ids = [i for i, _ in matched]
    x = np.empty((len(matched), *image_size, 3), dtype=np.float32)
    for row, (_, path) in enumerate(matched):
        x[row] = keras.utils.img_to_array(keras.utils.load_img(
            path, target_size=image_size, color_mode="rgb"
        ))
    x = keras.applications.xception.preprocess_input(x)
    y = labels.loc[patient_ids].to_numpy()
    return x, y, patient_ids

#     x_train, y_train, _ = load_images(train)
#     x_val, y_val, _ = load_images(validation)

#     base_model = keras.applications.Xception(
#         weights="imagenet",
#         include_top=False,
#         input_shape=(*image_size, 3),
#     )

#     # Freeze the pretrained layers and train a new classifier, as in day05_fungi.
#     base_model.trainable = False
#     model = keras.Sequential([
#         keras.Input(shape=(*image_size, 3)),
#         base_model,
#         layers.GlobalAveragePooling2D(),
#         layers.Dropout(0.2),
#         layers.Dense(units=2, activation="softmax"),
#     ])
#     model.summary()

#     model.compile(
#         loss="sparse_categorical_crossentropy",
#         optimizer=keras.optimizers.Adam(),
#         metrics=["accuracy"],
#     )

#     history = model.fit(
#         x_train, y_train,
#         batch_size=batch_size,
#         epochs=6,
#         validation_data=(x_val, y_val),
#     )

#     figure = plot_history(history)
#     figure.savefig(results_dir / "appendicitis_xception_history.png", dpi=300)
#     plt.close(figure)

#     # Average predictions across each test patient's ultrasound images.
#     del x_train, x_val
#     x_test, _, patient_ids = load_images(test)
#     probabilities = model.predict(x_test, batch_size=batch_size, verbose=0)[:, 1]
#     patient_probabilities = pd.Series(probabilities, index=patient_ids).groupby(level=0).mean()
#     predicted = test["US_Number"].map(patient_probabilities) >= 0.5
#     actual = test["Diagnosis"] == "appendicitis"
#     print(f"Xception patient-level test accuracy: {np.mean(predicted == actual):.4f}")


# def main():
#     # Check the classifier dependency before starting the feature extraction.
#     import sklearn  # noqa: F401

#     patients = pd.read_csv(data_dir / "clean_appendicitics.csv")
#     patients["Diagnosis"] = patients["Diagnosis"].str.strip().str.lower()
#     patients = patients[patients["Diagnosis"].isin(["appendicitis", "no appendicitis"])]
#     # Use the same eligible clinical predictors as 02_CART.R.
#     exclude = {"Diagnosis", "Management", "Severity", "US_Number", "Length_of_Stay"}
#     tabular_columns = [column for column in patients.columns if column not in exclude]

#     images = find_images(set(patients["US_Number"]))
#     if not images:
#         raise ValueError(f"No ultrasound images matched the patient IDs in {image_dir}")
#     print(f"Found {len(images)} images from {len(set(i for i, _ in images))} patients")

#     patient_features = extract_features(images)
#     image_columns = patient_features.columns.drop("US_Number").tolist()
#     patients = patients.merge(patient_features, on="US_Number", validate="one_to_one")
#     print(f"Matched patients: {len(patients)}")
#     print(f"Tabular predictors: {len(tabular_columns)} | Image predictors: {len(image_columns)}")

#     results_dir.mkdir(parents=True, exist_ok=True)
#     patient_features.to_csv(results_dir / "appendicitis_xception_features.csv", index=False)
#     compare_forests(patients, tabular_columns, image_columns)
#     train_xception(images, patients)


# if __name__ == "__main__":
#     main()
