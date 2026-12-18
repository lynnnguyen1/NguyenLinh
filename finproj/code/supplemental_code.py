'''
Put supplemental codes here 
'''

import matplotlib.pyplot as plt
### plotting history of training epochs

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

# history summary 
def history_summary(history):
    print(f"Final epoch ({len(history.history['loss'])}):")
    for key, values in history.history.items():
        print(f"  {key}: {values[-1]:.4f}")
