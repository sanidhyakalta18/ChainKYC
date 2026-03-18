import numpy as np
from chainkyc.pan_model import build_pan_classifier, CLASS_NAMES, MODEL_WEIGHTS_PATH
from chainkyc.pan_image_processing import preprocess_image_for_model


def predict(image_path):
    # Build model
    model = build_pan_classifier(input_shape=(299, 299, 3))

    # Load trained weights
    model.load_weights(MODEL_WEIGHTS_PATH)

    # Preprocess image
    img = preprocess_image_for_model(image_path)

    # Predict
    prediction = model.predict(img)[0]

    class_idx = np.argmax(prediction)

    print("Prediction:", CLASS_NAMES[class_idx])
    print("Confidence:", float(prediction[class_idx]))


if __name__ == "__main__":
    predict("test.jpg")
