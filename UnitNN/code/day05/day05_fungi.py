#CLAUDE>> Lines tagged "#CLAUDE>>" were written by Claude (an AI); lines tagged
#CLAUDE>> "#DAN>>" were written by Dan. These are learning suggestions only.
import json
import os
from pathlib import Path
import sys

os.environ["KERAS_BACKEND"] = "torch"  # Must come before importing Keras.

import keras
from keras import layers
import numpy as np
import matplotlib.pyplot as plt


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from supplemental_code import history_summary,plot_history

unit_dir = Path(__file__).resolve().parents[2]
data_file = unit_dir / "data" / "fungi_preprocessed.npz"
res_dir = unit_dir / "results" / "day05_fungi"

with np.load(data_file) as data:
    x_train = data["x_train"]
    y_train = data["y_train"]
    x_test = data["x_test"]
    y_test = data["y_test"]
    num_classes = len(data["class_names"])

#CLAUDE>> ISSUE: Only x_train is put back on 0-255 and passed through preprocess_input. x_test reaches
#CLAUDE>> the evaluate() call further down still in [0,1] and unprocessed, so the network is tested on
#CLAUDE>> images that look nothing like the ones it trained on. That is the likely reason validation is
#CLAUDE>> 67% and test is 48.33%. Apply the same two lines to x_test and rerun before comparing models.
#CLAUDE>> GOOD: Using the application's own preprocess_input, include_top=False and a frozen base is
#CLAUDE>> transfer learning as taught.
# Restore the 0–255 RGB scale expected by VGG19 preprocessing.
x_train *= 255.0
x_train = keras.applications.vgg19.preprocess_input(x_train)

base_model = keras.applications.VGG19(
    weights="imagenet",
    include_top=False,
    input_shape=(32, 32, 3),
)

# Freeze the pretrained layers
base_model.trainable = False
base_model.summary()

# Add a classifier for the fungi classes
model = keras.Sequential([
    keras.Input(shape=(32, 32, 3)),
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dropout(0.2),
    layers.Dense(units=num_classes, activation="softmax"),
])

model.summary()

model.compile(
    loss="sparse_categorical_crossentropy",
    optimizer=keras.optimizers.Adam(),
    metrics=["accuracy"],
)

#CLAUDE>> NOTE: VGG19 was trained on 224x224 images. At 32x32, its five pooling steps shrink each
#CLAUDE>> image to a single 1x1 cell, so little of what it learned can be used. If memory allows,
#CLAUDE>> larger images for this step alone (even 96x96) would be a fairer test of transfer learning.
history = model.fit(
    x_train, y_train,
    batch_size=32,
    epochs=6,
    validation_split=0.2,
)

#CLAUDE>> ISSUE: res_dir.mkdir(...) is near the bottom of this file, after this savefig. On a fresh
#CLAUDE>> clone with no results/day05_fungi folder the save fails. Your other scripts call mkdir
#CLAUDE>> right after defining res_dir; the same here fixes it.
figure = plot_history(history)
figure.savefig(res_dir /"history.png", dpi=300)
plt.close(figure)

history_summary(history)

test_metrics = model.evaluate(x_test, y_test, verbose=0, return_dict=True)
print(
    f"test loss: {test_metrics['loss']:.4f}; "
    f"test accuracy: {test_metrics['accuracy']:.4f}")

# borrowed from Dan
res_dir.mkdir(parents=True, exist_ok=True)
with open(res_dir / "VGG19ModelHistory_py.json", "w") as f:
    json.dump(history.history, f)

model.save(res_dir / "VGG19Model_py.keras", overwrite=True)
