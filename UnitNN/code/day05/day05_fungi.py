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

history = model.fit(
    x_train, y_train,
    batch_size=32,
    epochs=6,
    validation_split=0.2,
)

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
