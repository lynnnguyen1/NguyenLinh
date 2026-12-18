#CLAUDE>> Lines tagged "#CLAUDE>>" were written by Claude (an AI); lines tagged
#CLAUDE>> "#DAN>>" were written by Dan. These are learning suggestions only.
'''
Make a new script to visualize cases of mismatches in day 3 of gleu cnn  
also check the misclassified cases
GELU CNN trained with Ftrl has the highest accuracy with test set, but not 100%
so let us check where it did not perform well

(also debating if we should have Adadelta, which has highest accuracy in test set (but not validation) or this ftrl)

'''
import os
os.environ["KERAS_BACKEND"] = "torch"  # must come before importing keras

from pathlib import Path
import sys
import time # for comparing performance

import keras
from keras import layers
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from supplemental_code import history_summary, plot_history

unit_dir = Path(__file__).resolve().parents[2]
data_file = unit_dir / "data" / "fungi_preprocessed.npz"
res_dir = unit_dir / "results" / "day03_fungi"
res_dir.mkdir(parents=True, exist_ok=True)

with np.load(data_file) as data:
    x_train = data["x_train"]
    y_train = data["y_train"]
    x_test = data["x_test"]
    y_test = data["y_test"]
    class_names = data["class_names"].tolist()
    image_shape = tuple(int(dimension) for dimension in data["image_shape"])

print(f"Training images: {x_train.shape}")
print(f"Test images: {x_test.shape}")
print(f"Image shape: {image_shape}")
print(f"Classes: {class_names}")
print("Label mapping: "
    + ", ".join(f"{label}={name}" for label, name in enumerate(class_names))
)

#CLAUDE>> ISSUE: The header says Ftrl has the highest test accuracy, but your table has it lowest
#CLAUDE>> (12.51%) and Adagrad highest (63.84%). The log next to this script shows 28x28 images, so
#CLAUDE>> the choice probably dates from an earlier version. Loading gelu_adagrad.keras here would
#CLAUDE>> show which fungi are hard for your best model, which is the more useful picture.
## load in the trained model 
model_ftrl = keras.models.load_model(res_dir/"gelu_ftrl.keras")
if model_ftrl.input_shape[1:] != image_shape:
    raise ValueError("Run day03_fungi.py to train a model for the current image shape.")
model_ftrl.summary()

predictions = model_ftrl.predict(x_test, verbose=0).argmax(axis=1)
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
        x_test[i],
        cmap="gray",
        vmin=0,
        vmax=1,
        interpolation="nearest",)
    true_class = class_names[true_labels[i]]
    predicted_class = class_names[predictions[i]]
    ax.set_title(f"{true_class} / {predicted_class}", fontsize=8, pad=3)

fig.savefig(res_dir / "misclassified_ftlr.png", dpi=250)
plt.close(fig)
