import os
os.environ["KERAS_BACKEND"] = "torch" #must come before "import keras"
import keras
from keras import layers
import numpy as np
import matplotlib.pyplot as plt
import json

# get the current directory and adjust the res_dir to be in the results/day01_mnist folder
current_dir = os.path.dirname(os.path.abspath(__file__))
res_dir = os.path.join(current_dir, "../../results/day01_mnist")
# res_dir = "/Users/l233n428/Desktop/classes/Fall_26/NguyenLinh/UnitNN/results/day01_mnist"
os.makedirs(res_dir, exist_ok=True)

d = keras.datasets.mnist.load_data()
print(type(d)) #a tuple of two tuples, (train, test)
print(d[0][0].shape) 
# (60000, 28, 28) #60000 images, each 28 by 28 with a single channel (so grayscale)

# get x and y of train and test sets 
(x_train, y_train), (x_test, y_test) = d

# values we have to train (and test) on
print(np.unique(y_train))

# reshape, changing from 28x 28 matrix to 28^2 vector 
x_train = x_train.reshape(x_train.shape[0], 28**2)
print(x_train.shape)
x_test = x_test.reshape(x_test.shape[0], 28**2)
print(x_test.shape)

#rescale all predictors, makes NNs work better
print(x_train.min(), x_train.max())
print(x_test.min(), x_test.max())
# from 255 vector, rescale to 1 
x_train = x_train.astype("float32") / 255
x_test = x_test.astype("float32") / 255

### model 
# feedforward model / fully connected model
# sequential model as linear stack of layers 

# first model have dense with 2 relu and softmax
# mix in dropout
model1 = keras.Sequential([
    keras.Input(shape=(784,)),
    layers.Dense(units=256, activation="relu"),
    layers.Dropout(rate=0.4),
    layers.Dense(units=128, activation="relu"),
    layers.Dropout(rate=0.3),
    layers.Dense(units=10, activation="softmax")
])

model1.summary()
#  Total params: 235,146 (918.54 KB)
#  Trainable params: 235,146 (918.54 KB)
#  Non-trainable params: 0 (0.00 B)

# let us compile the model 1
model1.compile(
  loss="sparse_categorical_crossentropy",
  optimizer=keras.optimizers.RMSprop(),
  metrics=["accuracy"]
)

# fit the model 1
history1 = model1.fit(
  x_train, y_train,
  epochs=30, batch_size=128,
  validation_split=0.2)

# make a function for a plot to check how it was performing
def plot_history(h):
  ep = range(1, len(h.history["loss"]) + 1)
  fig, ax = plt.subplots(2, 1, sharex=True)
  ax[0].plot(ep, h.history["loss"], "o-", label="training")
  ax[0].plot(ep, h.history["val_loss"], "o-", label="validation")
  ax[0].set_ylabel("loss"); ax[0].legend()
  ax[1].plot(ep, h.history["accuracy"], "o-", label="training")
  ax[1].plot(ep, h.history["val_accuracy"], "o-", label="validation")
  ax[1].set_ylabel("accuracy"); ax[1].set_xlabel("epoch")
  return fig

#shows the history and save in results/day01
hist1_plt = plot_history(history1)
hist1_plt.savefig(os.path.join(res_dir, "history1.png"), dpi=300)
plt.close()

# show history summary
def history_summary(h):
  print("Final epoch (" + str(len(h.history["loss"])) + "):")
  for k, v in h.history.items():
    print("  " + k + ": " + str(round(v[-1], 4)))

#Shows final values
history_summary(history1)
# Final epoch (30):
#   accuracy: 0.9879
#   loss: 0.0418
#   val_accuracy: 0.9801
#   val_loss: 0.0988


