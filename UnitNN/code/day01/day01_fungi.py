#CLAUDE>> Lines tagged "#CLAUDE>>" were written by Claude (an AI); lines tagged
#CLAUDE>> "#DAN>>" were written by Dan. These are learning suggestions only.
import os
os.environ["KERAS_BACKEND"] = "torch"  # must come before importing keras

from pathlib import Path

import keras
from keras import layers
import numpy as np
import matplotlib.pyplot as plt

unit_dir = Path(__file__).resolve().parents[2]

# get our compressed preprocessed images 
data_file = unit_dir / "data" / "fungi_preprocessed.npz"
res_dir = unit_dir / "results" / "day01_fungi"
res_dir.mkdir(parents=True, exist_ok=True)

# if not data_file.is_file():
#     raise FileNotFoundError(
#         f"Preprocessed fungi data not found at {data_file}. "
#         "Run preprocess_fungi.py first."
#     )

# read in the preprocessed data
with np.load(data_file) as data:
    x_train = data["x_train"]
    y_train = data["y_train"]
    x_test = data["x_test"]
    y_test = data["y_test"]
    class_names = data["class_names"].tolist()

print(f"Training images: {x_train.shape}")
print(f"Test images: {x_test.shape}")
print(f"Classes: {class_names}")
print(
    "Label mapping: "
    + ", ".join(f"{label}={name}" for label, name in enumerate(class_names))
)
print(f"Training labels: {np.unique(y_train)}")
print("Training predictor range:", x_train.min(), x_train.max())
print("Test predictor range:", x_test.min(), x_test.max())

### model
# Feedforward / fully connected model
keras.utils.set_random_seed(42)
model1 = keras.Sequential([
    keras.Input(shape=x_train.shape[1:]),
    layers.Flatten(),
    layers.Dense(units=256, activation="relu"),
    layers.Dropout(rate=0.4),
    layers.Dense(units=128, activation="relu"),
    layers.Dropout(rate=0.3),
    layers.Dense(units=len(class_names), activation="softmax"),
])

model1.summary()
# Total params: 234,501 (916.02 KB)
#  Trainable params: 234,501 (916.02 KB)
#  Non-trainable params: 0 (0.00 B)

# start the training 
# compile
model1.compile(
    loss="sparse_categorical_crossentropy",
    optimizer=keras.optimizers.RMSprop(),
    metrics=["accuracy"],
)

# fit model 
#CLAUDE>> THINK: validation_split=0.2 takes the last 20% of x_train, which was shuffled photo by
#CLAUDE>> photo. So validation photos share specimens with training photos, while the test set does
#CLAUDE>> not. That is one reason validation tends to look a little better than test in your tables.
history1 = model1.fit(
    x_train,
    y_train,
    epochs=30,
    batch_size=128,
    validation_split=0.2,
)


def plot_history(history):
    epochs = range(1, len(history.history["loss"]) + 1)
    fig, ax = plt.subplots(2, 1, sharex=True)
    ax[0].plot(epochs, history.history["loss"], "o-", label="training")
    ax[0].plot(epochs, history.history["val_loss"], "o-", label="validation")
    ax[0].set_ylabel("loss")
    ax[0].legend()
    ax[1].plot(epochs, history.history["accuracy"], "o-", label="training")
    ax[1].plot(epochs, history.history["val_accuracy"], "o-", label="validation")
    ax[1].set_ylabel("accuracy")
    ax[1].set_xlabel("epoch")
    return fig


history1_plt = plot_history(history1)
history1_plt.savefig(res_dir / "history1.png", dpi=300)
plt.close(history1_plt)

test_loss, test_accuracy = model1.evaluate(x_test, y_test, verbose=0)
print(f"Test loss: {test_loss:.4f}")
print(f"Test accuracy: {test_accuracy:.4f}")


def history_summary(history):
    print(f"Final epoch ({len(history.history['loss'])}):")
    for key, values in history.history.items():
        print(f"  {key}: {values[-1]:.4f}")

# fin result
history_summary(history1)

#CLAUDE>> THINK: Training 0.4850, validation 0.4763 and test 0.4833 are almost one number, and model 3
#CLAUDE>> and VGG19 also report exactly 0.4833 on test. What share of y_test is the commonest class?
#CLAUDE>> Compare np.bincount(y_test) with np.bincount(model1.predict(x_test).argmax(axis=1)). If the
#CLAUDE>> model answers one class for every image, 48% is just that class's share: the baseline to beat.
# output - not really high accuracy (but happily that it's not randomly guess)
# Test loss: 1.3331
# Test accuracy: 0.4833
# Final epoch (30):
#   accuracy: 0.4850
#   loss: 1.3441
#   val_accuracy: 0.4763
#   val_loss: 1.3485

# each epoch has 47 images only so it might be hard to get high accuracy 

