#CLAUDE>> Lines tagged "#CLAUDE>>" were written by Claude (an AI); lines tagged
#CLAUDE>> "#DAN>>" were written by Dan. These are learning suggestions only.
'''
Actually this preprocess script were made thanks to github copilot and codex
since I'm not sure how to preprocess fungi images which is so complicated to me
I read through each line to make sure I understand what it's doing
(sorry and thank you Dan)

Preprocess fungi images for the UnitNN models.
Processed images are saved in a compressed npz file.
Images are resized to 32 x 32 RGB and rescaled to [0, 1].
Their height, width, and three color channels are preserved for Keras image layers.

Since day02 uses the same fungi dataset, preprocessing here avoids repeating the work.

With 256 x 256 will crash this preprocessing script in my machine
so I'll go with 32 x 32 - which can be used on VGG16 pretrained model for day 5

'''

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError


DEFAULT_DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "fungi"
DEFAULT_OUTPUT = Path(__file__).resolve().parents[2] / "data" / "fungi_preprocessed.npz"
IMAGE_SIZE = (32, 32)
IMAGE_SHAPE = (*IMAGE_SIZE, 3)
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def image_to_array(path):
    try:
        with Image.open(path) as image:
            image = image.convert("RGB").resize(
                IMAGE_SIZE, Image.Resampling.LANCZOS)
            return np.asarray(image, dtype=np.float32) / 255.0
    except (OSError, UnidentifiedImageError) as error:
        raise RuntimeError(f"Could not read image: {path}") from error


def main():
    parser = argparse.ArgumentParser(
        description="Preprocess class-folder fungi images for neural networks."
    )
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--test-fraction", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if not 0 < args.test_fraction < 1:
        parser.error("--test-fraction must be between 0 and 1")
    if not args.data_dir.is_dir():
        parser.error(f"data directory does not exist: {args.data_dir}")

    class_dirs = sorted(path for path in args.data_dir.iterdir() if path.is_dir())
    if not class_dirs:
        parser.error(f"no class folders found in: {args.data_dir}")

    rng = np.random.default_rng(args.seed)
    # Sorted folder names make each integer label map consistently to a class
    class_names = [path.name for path in class_dirs]
    train_paths, train_labels, test_paths, test_labels = [], [], [], []
    # let us structure as (samples, height, width, channels)

    for label, class_dir in enumerate(class_dirs):
        image_paths = sorted(
            path
            for path in class_dir.iterdir()
            if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
        )
        specimen_groups = {}
        # group based on file name
        for path in image_paths:
            # Remove a trailing view number so photos of one specimen stay together
            parts = path.stem.rsplit("_", 1)
            specimen = (
                parts[0]
                if len(parts) == 2 and parts[1].isdigit()
                else path.stem
            )
            specimen_groups.setdefault(specimen, []).append(path)

        group_names = sorted(specimen_groups)
        if len(group_names) < 2:
            parser.error(
                f"class folder must contain at least two specimens: {class_dir}"
            )

        #CLAUDE>> GOOD: Splitting by specimen is the right call. Several photos of one specimen look alike,
        #CLAUDE>> so keeping them on one side means the test set really is unseen fungi.
        # Split within each class by specimen to avoid near-duplicate photos in both sets
        # but also have to make sure that a class will be in both train and test sets
        shuffled = rng.permutation(len(group_names))
        test_count = min(
            len(group_names) - 1,
            max(1, round(len(group_names) * args.test_fraction)),
        )
        test_groups = {group_names[index] for index in shuffled[:test_count]}
        for specimen, paths in specimen_groups.items():
            if specimen in test_groups:
                test_paths.extend(paths)
                test_labels.extend([label] * len(paths))
            else:
                train_paths.extend(paths)
                train_labels.extend([label] * len(paths))

    # Shuffle samples within each split after collecting the per-class groups
    train_order = rng.permutation(len(train_paths))
    test_order = rng.permutation(len(test_paths))
    x_train = np.stack([image_to_array(train_paths[i]) for i in train_order])
    x_test = np.stack([image_to_array(test_paths[i]) for i in test_order])
    y_train = np.asarray(train_labels, dtype=np.int64)[train_order]
    y_test = np.asarray(test_labels, dtype=np.int64)[test_order]

    args.output.parent.mkdir(parents=True, exist_ok=True)
    # save processed ones in npz
    np.savez_compressed(
        args.output,
        x_train=x_train,
        y_train=y_train,
        x_test=x_test,
        y_test=y_test,
        class_names=np.asarray(class_names),
        image_shape=np.asarray(IMAGE_SHAPE),
    )
    print(f"Saved preprocessed data to {args.output}")
    print(f"Classes: {', '.join(class_names)}")
    print(
        "Label mapping: "
        + ", ".join(f"{label}={name}" for label, name in enumerate(class_names))
    )
    print(f"Training samples: {len(y_train)}; test samples: {len(y_test)}")
    print(f"Image shape: {x_train.shape[1:]}")


if __name__ == "__main__":
    main()
