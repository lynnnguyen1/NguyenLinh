#CLAUDE>> Lines tagged "#CLAUDE>>" were written by Claude (an AI); lines tagged
#CLAUDE>> "#DAN>>" were written by Dan. These are learning suggestions only.
import os
os.environ["KERAS_BACKEND"] = "torch"  # must come before importing keras

from pathlib import Path
import sys

import keras
from keras import layers
import numpy as np
import matplotlib.pyplot as plt

## import supplemtal code for plotting and history summary
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from supplemental_code import *

unit_dir = Path(__file__).resolve().parents[2]

# get our compressed preprocessed images 
data_file = unit_dir / "data" / "fungi_preprocessed.npz"
res_dir = unit_dir / "results" / "day02_fungi"
res_dir.mkdir(parents=True, exist_ok=True)

# read in the preprocessed data
with np.load(data_file) as data:
    x_train = data["x_train"]
    y_train = data["y_train"]
    x_test = data["x_test"]
    y_test = data["y_test"]
    class_names = data["class_names"].tolist()

# Convert RGB to grayscale since pre processed didnt get grayscale
# this part was written by codex
#CLAUDE>> THINK: Day 1 fed the dense network RGB; from here it gets grayscale. So model 2 differs from
#CLAUDE>> the day 1 model in two ways at once (color and dropout), and you cannot tell which one
#CLAUDE>> changed the result. Changing one thing at a time keeps comparisons readable.
if x_train.shape[-1] == 3:
    rgb_weights = np.array([[0.299], [0.587], [0.114]], dtype=np.float32)
    x_train = x_train @ rgb_weights
    x_test = x_test @ rgb_weights

print(f"Training images: {x_train.shape}")
print(f"Test images: {x_test.shape}")
print(f"Classes: {class_names}")
print(
    "Label mapping: "
    + ", ".join(f"{label}={name}" for label, name in enumerate(class_names))
)

# model - build new architecture

# model 2 - remove all drop out layers 
# but also since processed images were not 1d - gonna flatten it
keras.utils.set_random_seed(42)
model2 = keras.Sequential([
    keras.Input(shape=x_train.shape[1:]),
    layers.Flatten(),
    layers.Dense(units=256, activation="relu"),
    # layers.Dropout(rate=0.4),
    layers.Dense(units=128, activation="relu"),
    # layers.Dropout(rate=0.3),
    layers.Dense(units=len(class_names), activation="softmax"),
])

model2.summary()
# Total params: 234,501 (916.02 KB)
#  Trainable params: 234,501 (916.02 KB)
#  Non-trainable params: 0 (0.00 B)

# compile
model2.compile(
    loss="sparse_categorical_crossentropy",
    optimizer=keras.optimizers.RMSprop(),
    metrics=["accuracy"],
)

# fit model 2
history2 = model2.fit(
    x_train,
    y_train,
    epochs=30,
    batch_size=128,
    validation_split=0.2,
)


# check its performance 
history2_plt = plot_history(history2)
history2_plt.savefig(res_dir / "history2.png", dpi=300)
plt.close(history2_plt)

test_loss, test_accuracy = model2.evaluate(x_test, y_test, verbose=0)
print(f"Test loss: {test_loss:.4f}")
print(f"Test accuracy: {test_accuracy:.4f}")

history_summary(history2)
#CLAUDE>> ISSUE: These pasted numbers are from an earlier run. Your own log (output.txt in this
#CLAUDE>> folder) and the paper give model 2 test 0.0905 and validation 0.1138. Pasted results go
#CLAUDE>> stale; the same happened with the 30.74% note in day03_fungi.py (the log there says 50.58%).
# Test loss: 1.3398
# Test accuracy: 0.4839
# Final epoch (30):
#   accuracy: 0.4894
#   loss: 1.3311
#   val_accuracy: 0.4776
#   val_loss: 1.3734

#### 
# model 3 - add in one more layer with dropout
keras.utils.set_random_seed(42)
model3 = keras.Sequential([
    keras.Input(shape=x_train.shape[1:]),
    layers.Flatten(),
    layers.Dense(units=256, activation="relu"),
    layers.Dropout(rate=0.4),
    layers.Dense(units=128, activation="relu"),
    layers.Dropout(rate=0.3),
    layers.Dense(units=128, activation="relu"),
    layers.Dropout(rate=0.2),
    layers.Dense(units=len(class_names), activation="softmax"),
])

model3.summary()

# compile
model3.compile(
    loss="sparse_categorical_crossentropy",
    optimizer=keras.optimizers.RMSprop(),
    metrics=["accuracy"],
)

# fit model 
history3 = model3.fit(
    x_train,
    y_train,
    epochs=30,
    batch_size=128,
    validation_split=0.2,
)

# check its performance 
history3_plt = plot_history(history3)
history3_plt.savefig(res_dir / "history3.png", dpi=300)
plt.close(history3_plt)

test_loss, test_accuracy = model3.evaluate(x_test, y_test, verbose=0)
print(f"Test loss: {test_loss:.4f}")
print(f"Test accuracy: {test_accuracy:.4f}")

history_summary(history3)

# Test loss: 1.3219
# Test accuracy: 0.4833
# Final epoch (30):
#   accuracy: 0.4850
#   loss: 1.3447
#   val_accuracy: 0.4763
#   val_loss: 1.3416

# Linh's interpretation: surprisingly not better than model 2
# accuracy on test: 0.4833 vs 0.4839 of the model 2

#CLAUDE>> THINK: Model 2 has training accuracy 0.49 but validation 0.11 and test 0.09, with five
#CLAUDE>> classes, where blind guessing gets about 0.20. Your figure shows nearly every image called
#CLAUDE>> H6. A network that says H6 for everything scores exactly H6's share of the data. That is
#CLAUDE>> collapse onto one class, not overfitting (overfitting needs HIGH training accuracy).
#CLAUDE>> NOTE: The assignment's error display also asks for the predicted probabilities. Keep
#CLAUDE>> probs = model2.predict(x_test) and print probs[i] for each case shown; for a collapsed
#CLAUDE>> model you would see nearly the same five numbers every time. Model 3 is your better model.
# Sample test images misclassified by model 2 - our best model of day2
# suggested by codex and I think it looks nice so put it here
predictions = model2.predict(x_test, verbose=0).argmax(axis=1)
true_labels = y_test.ravel()
errors = np.flatnonzero(predictions != true_labels)
sample = np.random.default_rng(42).choice(
    errors, size=min(50, errors.size), replace=False
)

fig, axes = plt.subplots(5, 10, figsize=(10, 5.65), layout="constrained")
for ax in axes.flat:
    ax.set_axis_off()
for ax, i in zip(axes.flat, sample):
    ax.imshow(
        x_test[i, :, :, 0],
        cmap="gray",
        vmin=0,
        vmax=1,
        interpolation="nearest",)
    true_class = class_names[true_labels[i]]
    predicted_class = class_names[predictions[i]]
    ax.set_title(f"{true_class} / {predicted_class}", fontsize=8, pad=3)

fig.savefig(res_dir / "misclassified.png", dpi=250)
plt.close(fig)

