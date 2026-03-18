"""
Train the InceptionV3-based PAN classifier on a real dataset.

Expected dataset structure (you must prepare this yourself, with anonymised / consented data):

    ChainKYC/
      data/
        pan_dataset/
          train/
            PAN Card/
              img1.jpg
              img2.jpg
              ...
            Not PAN Card/
              ...
            Suspicious/
              ...
          val/
            PAN Card/
            Not PAN Card/
            Suspicious/

Run:

    cd ChainKYC
    python train_pan_model.py

This will output weights to: models/pan_inception_v3.h5
The main app (`pan_model.get_model`) will automatically load them if present.
"""

from pathlib import Path

import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping

from chainkyc.pan_model import build_pan_classifier, CLASS_NAMES, MODEL_WEIGHTS_PATH
from chainkyc.config import DATA_DIR


def train(
    batch_size: int = 16,
    epochs: int = 10,
) -> None:
    dataset_root = DATA_DIR / "pan_dataset"
    train_dir = dataset_root / "train"
    val_dir = dataset_root / "val"

    if not train_dir.exists() or not val_dir.exists():
        raise FileNotFoundError(
            f"Expected dataset folders at {train_dir} and {val_dir}. "
            "See train_pan_model.py docstring for the required structure."
        )

    input_size = (299, 299)

    train_datagen = ImageDataGenerator(
        rescale=1.0 / 255.0,
        rotation_range=5,
        width_shift_range=0.05,
        height_shift_range=0.05,
        brightness_range=(0.9, 1.1),
        zoom_range=0.1,
        horizontal_flip=False,
        fill_mode="nearest",
    )

    val_datagen = ImageDataGenerator(rescale=1.0 / 255.0)

    train_gen = train_datagen.flow_from_directory(
        str(train_dir),
        target_size=input_size,
        batch_size=batch_size,
        classes=CLASS_NAMES,
        class_mode="categorical",
    )

    val_gen = val_datagen.flow_from_directory(
        str(val_dir),
        target_size=input_size,
        batch_size=batch_size,
        classes=CLASS_NAMES,
        class_mode="categorical",
    )

    model = build_pan_classifier(input_shape=(input_size[0], input_size[1], 3))

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    MODEL_WEIGHTS_PATH.parent.mkdir(exist_ok=True, parents=True)

    checkpoint_cb = ModelCheckpoint(
        filepath=str(MODEL_WEIGHTS_PATH),
        monitor="val_accuracy",
        save_best_only=True,
        save_weights_only=True,
        verbose=1,
    )
    earlystop_cb = EarlyStopping(
        monitor="val_accuracy",
        patience=3,
        restore_best_weights=True,
        verbose=1,
    )

    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=epochs,
        callbacks=[checkpoint_cb, earlystop_cb],
    )

    print(f"Training complete. Best weights saved to: {MODEL_WEIGHTS_PATH}")


if __name__ == "__main__":
    train()

