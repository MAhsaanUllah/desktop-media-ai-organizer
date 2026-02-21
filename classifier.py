import os
import tensorflow as tf
import numpy as np
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.preprocessing import image
from config import IMAGE_SIZE, MODEL_PATH, CATEGORIES

class ImageClassifier:
    def __init__(self):
        self.model = None
        self.load_error = None
        if os.path.exists(MODEL_PATH):
            try:
                # Basic load checks
                custom_objects = {}
                
                # Fix for TF 2.9.x TFOpLambda deserialization (hidden internal layer)
                try:
                    from tensorflow.python.keras.layers import core
                    if hasattr(core, 'TFOpLambda'): custom_objects['TFOpLambda'] = core.TFOpLambda
                    if hasattr(core, 'SlicingOpLambda'): custom_objects['SlicingOpLambda'] = core.SlicingOpLambda
                except ImportError:
                    pass # Ignore if strict environment prevents internal access
                
                # Public alias check
                if hasattr(tf.keras.layers, 'TFOpLambda'):
                     custom_objects['TFOpLambda'] = tf.keras.layers.TFOpLambda
                if hasattr(tf.keras.layers, 'SlicingOpLambda'):
                     custom_objects['SlicingOpLambda'] = tf.keras.layers.SlicingOpLambda

                self.model = tf.keras.models.load_model(MODEL_PATH, custom_objects=custom_objects)
                
                # Warmup
                dummy = np.zeros((1, IMAGE_SIZE[0], IMAGE_SIZE[1], 3))
                # preprocess_input expects float inputs for MobileNetV3 usually
                dummy = preprocess_input(dummy)
                self.model.predict(dummy, verbose=0)
                
            except Exception as e:
                import traceback
                self.load_error = f"{str(e)}\n{traceback.format_exc()}"
                print(f"❌ Model load error: {e}")
                self.model = None
        else:
            self.load_error = f"File not found at: {os.path.abspath(MODEL_PATH)}"
            print(f"⚠️ Model not found at {MODEL_PATH}")

    def predict(self, image_path):
        if not self.model:
            return None, 0.0

        try:
            img = image.load_img(image_path, target_size=IMAGE_SIZE)
            img_array = image.img_to_array(img)
            img_array = np.expand_dims(img_array, axis=0)
            img_array = preprocess_input(img_array)

            predictions = self.model.predict(img_array, verbose=0)
            
            # predictions shape (1, num_classes)
            class_index = int(np.argmax(predictions[0]))
            confidence = float(np.max(predictions[0]))

            if class_index < len(CATEGORIES):
                return CATEGORIES[class_index], confidence
            
            return None, 0.0
        except Exception as e:
            print(f"Prediction error for {image_path}: {e}")
            return None, 0.0
