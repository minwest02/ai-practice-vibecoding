# Created: 2026-12-09 18:55 (KST)
# Last modified: 2026-12-09 19:20 (KST)
"""
Shared handwriting digit model for both desktop_version and web_version.

- Trains a multi-layer perceptron (MLP) on the MNIST dataset (70,000 images, 28x28).
- If MNIST cannot be downloaded (offline), falls back to scikit-learn's built-in
  8x8 digits dataset so the program still runs.
- The trained model is cached in model.joblib, so training only happens once.
"""
import os
import time

import joblib
import numpy as np
import sklearn
from PIL import Image, ImageOps
from sklearn.neural_network import MLPClassifier

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.joblib")


def _load_mnist():
    """Download MNIST from OpenML. Returns (X, y, image_size) or None when offline."""
    from sklearn.datasets import fetch_openml

    try:
        print("Downloading MNIST dataset (first run only, about 15 MB)...")
        mnist = fetch_openml("mnist_784", version=1, as_frame=False, parser="auto")
        X = mnist.data.astype(np.float32) / 255.0
        y = mnist.target.astype(int)
        return X, y, 28
    except Exception as exc:  # network error, proxy, etc.
        print(f"Could not download MNIST ({exc.__class__.__name__}). Using built-in 8x8 digits instead.")
        return None


def _load_small_digits():
    """scikit-learn's bundled 8x8 digits dataset (1,797 images, works offline)."""
    from sklearn.datasets import load_digits

    digits = load_digits()
    X = digits.data.astype(np.float32) / 16.0
    return X, digits.target.astype(int), 8


def train_model():
    """Train the classifier and save it to MODEL_PATH. Returns the model bundle."""
    data = _load_mnist() or _load_small_digits()
    X, y, size = data

    # MNIST convention: first 60,000 images for training, the rest for testing.
    split = 60000 if size == 28 else int(len(X) * 0.85)
    X_train, X_test, y_train, y_test = X[:split], X[split:], y[:split], y[split:]

    print(f"Training MLP on {len(X_train):,} images ({size}x{size})... this can take 1-3 minutes.")
    start = time.time()
    model = MLPClassifier(
        hidden_layer_sizes=(256, 128),
        activation="relu",
        alpha=1e-4,
        batch_size=128,
        learning_rate_init=1e-3,
        max_iter=20 if size == 28 else 300,
        early_stopping=(size == 28),
        random_state=42,
    )
    model.fit(X_train, y_train)
    accuracy = model.score(X_test, y_test)
    print(f"Done in {time.time() - start:.1f}s. Test accuracy: {accuracy * 100:.2f}%")

    bundle = {
        "model": model,
        "size": size,
        "accuracy": float(accuracy),
        "dataset": "MNIST" if size == 28 else "sklearn digits (8x8)",
        "sklearn_version": sklearn.__version__,
    }
    joblib.dump(bundle, MODEL_PATH)
    return bundle


def load_or_train():
    """Load the cached model if it exists and matches this scikit-learn version."""
    if os.path.exists(MODEL_PATH):
        try:
            bundle = joblib.load(MODEL_PATH)
            if bundle.get("sklearn_version") == sklearn.__version__:
                print(f"Loaded cached model ({bundle['dataset']}, accuracy {bundle['accuracy'] * 100:.2f}%).")
                return bundle
        except Exception:
            pass
        print("Cached model is outdated. Retraining...")
    return train_model()


def preprocess(image, size=28):
    """
    Convert a drawing (dark digit on light background, any size) into the
    same format the model was trained on: a light digit on a dark background,
    fitted into a 20x20 box and centered by its center of mass in 28x28 (MNIST style).
    Returns a flat float array, or None if the canvas is empty.
    """
    gray = ImageOps.invert(image.convert("L"))          # digit becomes white
    arr = np.asarray(gray, dtype=np.float32)
    arr[arr < 30] = 0                                    # remove faint noise

    ys, xs = np.nonzero(arr)
    if len(xs) == 0:
        return None
    cropped = gray.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

    if size != 28:
        # The 8x8 fallback dataset fills almost the whole frame:
        # pad the crop to a square with a small margin, then shrink it.
        w, h = cropped.size
        side = int(max(w, h) * 1.15)
        square = Image.new("L", (side, side), 0)
        square.paste(cropped, ((side - w) // 2, (side - h) // 2))
        small = square.resize((size, size), Image.BOX)
        return np.asarray(small, dtype=np.float32).reshape(1, -1) / 255.0

    # Fit the longest side into 20 pixels, keeping the aspect ratio.
    w, h = cropped.size
    scale = 20.0 / max(w, h)
    new_w, new_h = max(1, round(w * scale)), max(1, round(h * scale))
    cropped = cropped.resize((new_w, new_h), Image.LANCZOS)

    canvas = Image.new("L", (28, 28), 0)
    canvas.paste(cropped, ((28 - new_w) // 2, (28 - new_h) // 2))

    # Shift so the center of mass sits in the middle, like MNIST.
    a = np.asarray(canvas, dtype=np.float32)
    total = a.sum()
    if total > 0:
        cy = (a.sum(axis=1) * np.arange(28)).sum() / total
        cx = (a.sum(axis=0) * np.arange(28)).sum() / total
        shift_x, shift_y = int(round(14 - cx)), int(round(14 - cy))
        a = np.roll(np.roll(a, shift_y, axis=0), shift_x, axis=1)
        canvas = Image.fromarray(a.astype(np.uint8))

    return np.asarray(canvas, dtype=np.float32).reshape(1, -1) / 255.0


def predict(bundle, image):
    """Return (digit, confidence, probabilities[10]) or None for an empty drawing."""
    x = preprocess(image, bundle["size"])
    if x is None:
        return None
    probs = bundle["model"].predict_proba(x)[0]
    digit = int(np.argmax(probs))
    return digit, float(probs[digit]), [float(p) for p in probs]


if __name__ == "__main__":
    # `python digit_model.py` retrains the model from scratch.
    if os.path.exists(MODEL_PATH):
        os.remove(MODEL_PATH)
    train_model()
