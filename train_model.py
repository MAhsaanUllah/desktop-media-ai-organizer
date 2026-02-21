"""
Model Training Script - MobileNetV2 Transfer Learning
Correctly uses preprocess_input to match inference pipeline.
"""
import os
import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from config import IMAGE_SIZE, MODEL_PATH, CATEGORIES

TRAIN_DIR = "dataset/train"
VAL_DIR   = "dataset/val"
BATCH_SIZE = 32
EPOCHS     = 20

def train():
    # ── Sanity Checks ──
    if not os.path.exists(TRAIN_DIR):
        print(f"❌ Training directory not found: {TRAIN_DIR}")
        return

    total = sum(len(f) for _, _, f in os.walk(TRAIN_DIR))
    if total == 0:
        print("❌ No images found in dataset/train.")
        return

    print(f"✅ Found {total} images in {TRAIN_DIR}")

    # ── Data Generators ──
    # IMPORTANT: use preprocessing_function=preprocess_input (NOT rescale)
    # This matches what classifier.py does during inference.
    train_datagen = ImageDataGenerator(
        preprocessing_function=preprocess_input,
        horizontal_flip=True,
        rotation_range=10,
        zoom_range=0.1,
        width_shift_range=0.1,
        height_shift_range=0.1
    )

    # Use val/ folder if it exists, otherwise do a split from train/
    if os.path.exists(VAL_DIR) and any(
        os.listdir(os.path.join(VAL_DIR, c))
        for c in CATEGORIES
        if os.path.isdir(os.path.join(VAL_DIR, c))
    ):
        val_datagen = ImageDataGenerator(preprocessing_function=preprocess_input)

        train_gen = train_datagen.flow_from_directory(
            TRAIN_DIR,
            target_size=IMAGE_SIZE,
            batch_size=BATCH_SIZE,
            class_mode="categorical",
            classes=CATEGORIES       # Force order to match CATEGORIES list
        )
        val_gen = val_datagen.flow_from_directory(
            VAL_DIR,
            target_size=IMAGE_SIZE,
            batch_size=BATCH_SIZE,
            class_mode="categorical",
            classes=CATEGORIES
        )
        print(f"✅ Using dedicated val/ folder for validation.")
    else:
        # Fallback: 80/20 split from train/
        train_datagen_split = ImageDataGenerator(
            preprocessing_function=preprocess_input,
            horizontal_flip=True,
            zoom_range=0.1,
            validation_split=0.2
        )
        train_gen = train_datagen_split.flow_from_directory(
            TRAIN_DIR,
            target_size=IMAGE_SIZE,
            batch_size=BATCH_SIZE,
            class_mode="categorical",
            classes=CATEGORIES,
            subset="training"
        )
        val_gen = train_datagen_split.flow_from_directory(
            TRAIN_DIR,
            target_size=IMAGE_SIZE,
            batch_size=BATCH_SIZE,
            class_mode="categorical",
            classes=CATEGORIES,
            subset="validation"
        )
        print("⚠️  No val/ folder found — using 80/20 split from train/.")

    print(f"\nClass mapping: {train_gen.class_indices}")
    print(f"Train samples: {train_gen.samples} | Val samples: {val_gen.samples}\n")

    # ── Model Architecture ──
    base_model = MobileNetV2(
        weights="imagenet",
        include_top=False,
        input_shape=(IMAGE_SIZE[0], IMAGE_SIZE[1], 3)
    )
    base_model.trainable = False  # Freeze base, train only the head

    model = Sequential([
        base_model,
        GlobalAveragePooling2D(),
        Dense(256, activation="relu"),
        Dropout(0.4),
        Dense(len(CATEGORIES), activation="softmax")
    ])

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"]
    )

    model.summary()

    # ── Callbacks ──
    callbacks = [
        EarlyStopping(monitor="val_accuracy", patience=5, restore_best_weights=True, verbose=1),
        ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3, verbose=1, min_lr=1e-6)
    ]

    # ── Training ──
    print("\n🚀 Starting training...\n")
    history = model.fit(
        train_gen,
        epochs=EPOCHS,
        validation_data=val_gen,
        callbacks=callbacks
    )

    final_val_acc = max(history.history.get("val_accuracy", [0]))
    print(f"\n🏆 Best validation accuracy: {final_val_acc:.2%}")

    # ── Save Model ──
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    model.save(MODEL_PATH)
    print(f"✅ Model saved to: {MODEL_PATH}")

    if final_val_acc < 0.60:
        print("⚠️  Accuracy is low — consider adding more images per category.")
    elif final_val_acc >= 0.85:
        print("🎉 Excellent accuracy! Model is production-ready.")
    else:
        print("👍 Good accuracy. Model should work well.")

if __name__ == "__main__":
    train()
