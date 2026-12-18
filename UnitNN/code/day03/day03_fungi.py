#CLAUDE>> Lines tagged "#CLAUDE>>" were written by Claude (an AI); lines tagged
#CLAUDE>> "#DAN>>" were written by Dan. These are learning suggestions only.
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

#CLAUDE>> GOOD: One function that compiles, fits, plots and evaluates means all five CNNs are treated
#CLAUDE>> identically, which is what makes them comparable.
# make a function to loop thru since we'll try different optimizers
def fit_and_save(model, name, optimizer):
    model.compile(
        loss="sparse_categorical_crossentropy",
        optimizer=optimizer,
        metrics=["accuracy"],
    )
    start = time.perf_counter()
    history = model.fit(
        x_train,
        y_train,
        batch_size=32,
        epochs=10,
        validation_split=0.2,
    )
    elapsed = time.perf_counter() - start

    history_summary(history)
    figure = plot_history(history)
    figure.savefig(res_dir / f"{name}_history.png", dpi=300)
    plt.close(figure)

    test_metrics = model.evaluate(x_test, y_test, verbose=0, return_dict=True)
    print(
        f"{name} test loss: {test_metrics['loss']:.4f}; "
        f"test accuracy: {test_metrics['accuracy']:.4f}"
    )

# The convolutional layers receive each image with full shape 
# also not adding dropout here - wanna see how baseline of cnn perform
model1 = keras.Sequential([
    keras.Input(shape=image_shape),
    layers.Conv2D(filters=16, kernel_size=3, padding="same", activation="relu"), # 16 bias with 3x3 kernel
    layers.MaxPooling2D(pool_size=2),
    layers.Conv2D(filters=32, kernel_size=3, padding="same", activation="relu"),
    layers.MaxPooling2D(pool_size=2),
    layers.Flatten(),
    layers.Dense(256, activation="relu"),
    layers.Dense(len(class_names), activation="softmax"),
])
model1.summary()
results = {
    "cnn_baseline": fit_and_save(
        model1, "cnn_baseline", keras.optimizers.RMSprop())
}

### Linh's note: test set: accuracy of baseline model at 30.74%
# it's not really good though

# Add dropout to reduce overfitting - 
model2 = keras.Sequential([
    keras.Input(shape=image_shape),
    layers.Conv2D(filters=16, kernel_size=3, padding="same", activation="relu"),
    layers.MaxPooling2D(pool_size=2),
    layers.Dropout(0.4),
    layers.Conv2D(filters=32, kernel_size=3, padding="same", activation="relu"),
    layers.MaxPooling2D(pool_size=2),
    layers.Dropout(0.3),
    layers.Flatten(),
    layers.Dense(256, activation="relu"),
    layers.Dropout(0.2),
    layers.Dense(len(class_names), activation="softmax"),
])
model2.summary()
results["cnn_dropout"] = fit_and_save(
    model2, "cnn_dropout", keras.optimizers.RMSprop())

## Linh: Higher accuracy! not that high either way but better than overfittimg

# gonna try out new activation 
# then let us compare optimizers using a GELU CNN activation
# but also this activation will not be used as the separate layer?
# found the structure here https://towardsai.com/p/l/gelu-gaussian-error-linear-unit-code-python-tf-torch 
def gelu_cnn(): 
    model = keras.Sequential([
        keras.Input(shape=image_shape),
        layers.Conv2D(32, (3, 3), padding="same", activation="gelu"),
        layers.BatchNormalization(),
        layers.MaxPooling2D(pool_size=(2, 2)),

        layers.Conv2D(64, (3, 3), padding="same", activation="gelu"),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),

        layers.Flatten(),
        layers.Dense(128, activation="gelu"),
        layers.Dropout(0.5),
        layers.Dense(len(class_names), activation="softmax"),
    ])
    return model

#CLAUDE>> THINK: Adadelta and Ftrl reach 66-68% training accuracy but 24% and 16% validation, while
#CLAUDE>> Adagrad on the same network gets 66% validation. Check np.bincount of each model's
#CLAUDE>> predictions (one class again?) and the learning rates, which differ a lot (0.01, 1.0, 0.05).
#CLAUDE>> As written this compares optimizer plus learning rate, not optimizer alone.
# different optimizers 
optimizer_options={
    "gelu_adagrad": keras.optimizers.Adagrad(learning_rate=0.01),
    "gelu_adadelta": keras.optimizers.Adadelta(learning_rate=1.0, rho=0.95),
    "gelu_ftrl": keras.optimizers.Ftrl(learning_rate=0.05),}

# gonna save the models too
model_filenames = {
    "gelu_adagrad": "gelu_adagrad.keras",
    "gelu_adadelta": "gelu_adadelta.keras",
    "gelu_ftrl": "gelu_ftrl.keras",
}

for name, optimizer in optimizer_options.items():
    model = gelu_cnn()
    model.summary()
    results[name] = fit_and_save(model, name, optimizer)

    filename = model_filenames[name]
    model.save(res_dir/filename, overwrite=True)
    print(f"Saved {name} to {filename}") 

# save results 
# with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
#     writer = csv.writer(csvfile)

#     for root, dirs, files in os.walk(folder_path):
#         for filename in files:
#             writer.writerow([filename])

