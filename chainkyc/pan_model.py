from pathlib import Path
from typing import Tuple, List

import numpy as np
from tensorflow.keras.applications import InceptionV3
from tensorflow.keras import layers, models

from .pan_image_processing import preprocess_image_for_model
from .config import ROOT_DIR


CLASS_NAMES: List[str] = ["PAN Card", "Not PAN Card", "Suspicious"]

# Default location where fine-tuned weights will be stored/loaded
MODEL_DIR = ROOT_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)
MODEL_WEIGHTS_PATH = MODEL_DIR / "pan_inception_v3.weights.h5"

_model: models.Model | None = None


def build_pan_classifier(input_shape: Tuple[int, int, int] = (299, 299, 3)) -> models.Model:
    """
    Build an InceptionV3-based classifier for 3 classes:
    - PAN Card
    - Not PAN Card
    - Suspicious

    Uses ImageNet-pretrained InceptionV3 as base, with a small custom head.
    For real use, you should fine-tune this model on labeled PAN data and save
    the weights to MODEL_WEIGHTS_PATH.
    """
    base = InceptionV3(include_top=False, weights="imagenet", input_shape=input_shape)

    # Unfreeze a few top layers of the base model for fine-tuning.
    # Example: Unfreeze the last 50 layers, but keep BatchNormalization layers frozen.
    for layer in base.layers[-50:]:
        if isinstance(layer, layers.BatchNormalization):
            # It's often better to keep BN layers frozen when fine-tuning.
            layer.trainable = False
        else:
            layer.trainable = True
    x = layers.GlobalAveragePooling2D()(base.output)
    x = layers.Dense(256, activation="relu")(x)
    x = layers.Dropout(0.4)(x)
    output = layers.Dense(len(CLASS_NAMES), activation="softmax")(x)

    model = models.Model(inputs=base.input, outputs=output)
    return model


def get_model() -> models.Model:
    """
    Return the PAN classifier model.

    If fine-tuned weights are found at MODEL_WEIGHTS_PATH, they are loaded.
    Otherwise, a randomly initialized head is used (ImageNet base only).
    """
    global _model
    if _model is None:
        model = build_pan_classifier()
        if MODEL_WEIGHTS_PATH.exists():
            model.load_weights(MODEL_WEIGHTS_PATH)
        _model = model
    return _model


def classify_pan_image(image_path: Path) -> Tuple[str, float, np.ndarray]:
    """
    Classify an image into one of the PAN-related classes.

    Returns:
    - label: predicted class name
    - confidence: predicted probability for that class
    - probs: full probability vector for debugging
    """
    model = get_model()
    img = preprocess_image_for_model(image_path)
    batch = np.expand_dims(img, axis=0)

    preds = model.predict(batch, verbose=0)[0]
    idx = int(np.argmax(preds))
    label = CLASS_NAMES[idx]
    confidence = float(preds[idx])
    return label, confidence, preds

