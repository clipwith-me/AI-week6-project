"""
Edge AI Prototype - Image Classification Model Training
Task: Train a lightweight image classification model for recyclable items
Author: AI Week 6 Assignment
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.applications import MobileNetV2
import numpy as np
import matplotlib.pyplot as plt
import os
import json

# Set random seeds for reproducibility
np.random.seed(42)
tf.random.set_seed(42)

class RecyclableClassifier:
    """
    Lightweight image classifier for recyclable items using MobileNetV2
    Optimized for edge deployment with minimal parameters
    """

    def __init__(self, num_classes=6, img_size=224):
        """
        Initialize the classifier

        Args:
            num_classes: Number of recyclable categories
            img_size: Input image size (224x224 for MobileNetV2)
        """
        self.num_classes = num_classes
        self.img_size = img_size
        self.model = None
        self.history = None

        # Recyclable categories
        self.categories = [
            'cardboard',
            'glass',
            'metal',
            'paper',
            'plastic',
            'trash'
        ]

    def create_model(self):
        """
        Create MobileNetV2-based lightweight model

        Returns:
            Compiled Keras model
        """
        # Load pre-trained MobileNetV2 (lightweight architecture)
        base_model = MobileNetV2(
            input_shape=(self.img_size, self.img_size, 3),
            include_top=False,
            weights='imagenet'
        )

        # Freeze base model layers (transfer learning)
        base_model.trainable = False

        # Create model architecture
        inputs = keras.Input(shape=(self.img_size, self.img_size, 3))

        # Preprocessing
        x = keras.applications.mobilenet_v2.preprocess_input(inputs)

        # Base model
        x = base_model(x, training=False)

        # Classification head
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.Dropout(0.2)(x)
        outputs = layers.Dense(self.num_classes, activation='softmax')(x)

        # Create model
        model = keras.Model(inputs, outputs)

        # Compile model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )

        self.model = model
        return model

    def create_synthetic_dataset(self, samples_per_class=200):
        """
        Create synthetic dataset for demonstration
        In production, replace with real recyclable item images

        Args:
            samples_per_class: Number of samples per category

        Returns:
            (X_train, y_train, X_test, y_test)
        """
        print("Creating synthetic dataset...")
        print(f"Generating {samples_per_class * self.num_classes} training samples")

        # Generate synthetic images with different patterns
        X_train = []
        y_train = []
        X_test = []
        y_test = []

        for class_idx in range(self.num_classes):
            # Training samples (80%)
            train_samples = int(samples_per_class * 0.8)
            for i in range(train_samples):
                # Create synthetic image with class-specific patterns
                img = self._generate_class_image(class_idx, i)
                X_train.append(img)
                y_train.append(class_idx)

            # Test samples (20%)
            test_samples = samples_per_class - train_samples
            for i in range(test_samples):
                img = self._generate_class_image(class_idx, i + 1000)
                X_test.append(img)
                y_test.append(class_idx)

        # Convert to numpy arrays
        X_train = np.array(X_train, dtype=np.float32)
        y_train = np.array(y_train, dtype=np.int32)
        X_test = np.array(X_test, dtype=np.float32)
        y_test = np.array(y_test, dtype=np.int32)

        # Normalize to [0, 1]
        X_train = X_train / 255.0
        X_test = X_test / 255.0

        # Shuffle
        train_indices = np.random.permutation(len(X_train))
        X_train = X_train[train_indices]
        y_train = y_train[train_indices]

        print(f"Dataset created: {len(X_train)} training, {len(X_test)} test samples")
        return X_train, y_train, X_test, y_test

    def _generate_class_image(self, class_idx, seed):
        """
        Generate synthetic image with class-specific characteristics

        Args:
            class_idx: Class index
            seed: Random seed for variation

        Returns:
            Synthetic image (224x224x3)
        """
        np.random.seed(seed)

        # Base colors for each class
        base_colors = [
            [139, 90, 43],    # cardboard: brown
            [100, 200, 100],  # glass: green
            [180, 180, 180],  # metal: gray
            [255, 255, 240],  # paper: white
            [50, 100, 200],   # plastic: blue
            [100, 100, 100]   # trash: dark gray
        ]

        # Create image with class-specific color
        img = np.ones((self.img_size, self.img_size, 3)) * base_colors[class_idx]

        # Add noise
        noise = np.random.randint(-30, 30, (self.img_size, self.img_size, 3))
        img = np.clip(img + noise, 0, 255)

        # Add class-specific patterns
        if class_idx == 0:  # cardboard: boxes
            self._add_rectangles(img, 3)
        elif class_idx == 1:  # glass: circular patterns
            self._add_circles(img, 2)
        elif class_idx == 2:  # metal: reflective patterns
            self._add_gradients(img)
        elif class_idx == 3:  # paper: text-like lines
            self._add_lines(img, 10)
        elif class_idx == 4:  # plastic: smooth texture
            img = np.clip(img + np.random.randint(-10, 10, img.shape), 0, 255)

        return img.astype(np.uint8)

    def _add_rectangles(self, img, count):
        """Add rectangle patterns to image"""
        for _ in range(count):
            x1 = np.random.randint(0, self.img_size - 50)
            y1 = np.random.randint(0, self.img_size - 50)
            w = np.random.randint(20, 80)
            h = np.random.randint(20, 80)
            color = np.random.randint(50, 200, 3)
            img[y1:y1+h, x1:x1+w] = color

    def _add_circles(self, img, count):
        """Add circular patterns to image"""
        for _ in range(count):
            center_x = np.random.randint(30, self.img_size - 30)
            center_y = np.random.randint(30, self.img_size - 30)
            radius = np.random.randint(15, 40)
            color = np.random.randint(50, 200, 3)

            y, x = np.ogrid[:self.img_size, :self.img_size]
            mask = (x - center_x)**2 + (y - center_y)**2 <= radius**2
            img[mask] = color

    def _add_gradients(self, img):
        """Add gradient patterns to image"""
        gradient = np.linspace(0, 100, self.img_size)
        img[:, :, 0] += gradient[np.newaxis, :]
        img[:, :, 1] += gradient[:, np.newaxis]
        np.clip(img, 0, 255, out=img)

    def _add_lines(self, img, count):
        """Add line patterns to image"""
        for _ in range(count):
            y = np.random.randint(0, self.img_size)
            thickness = np.random.randint(1, 3)
            color = np.random.randint(0, 100, 3)
            img[y:y+thickness, :] = color

    def train(self, X_train, y_train, X_val, y_val, epochs=10, batch_size=32):
        """
        Train the model

        Args:
            X_train: Training images
            y_train: Training labels
            X_val: Validation images
            y_val: Validation labels
            epochs: Number of training epochs
            batch_size: Batch size

        Returns:
            Training history
        """
        print(f"\nTraining model for {epochs} epochs...")
        print(f"Training samples: {len(X_train)}")
        print(f"Validation samples: {len(X_val)}")

        # Train model
        self.history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            verbose=1
        )

        return self.history

    def evaluate(self, X_test, y_test):
        """
        Evaluate model on test set

        Args:
            X_test: Test images
            y_test: Test labels

        Returns:
            (loss, accuracy)
        """
        print("\nEvaluating model on test set...")
        loss, accuracy = self.model.evaluate(X_test, y_test, verbose=0)
        print(f"Test Loss: {loss:.4f}")
        print(f"Test Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")

        return loss, accuracy

    def plot_training_history(self, save_path='training_history.png'):
        """
        Plot training history

        Args:
            save_path: Path to save plot
        """
        if self.history is None:
            print("No training history available")
            return

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

        # Plot accuracy
        ax1.plot(self.history.history['accuracy'], label='Train Accuracy')
        ax1.plot(self.history.history['val_accuracy'], label='Val Accuracy')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Accuracy')
        ax1.set_title('Model Accuracy')
        ax1.legend()
        ax1.grid(True)

        # Plot loss
        ax2.plot(self.history.history['loss'], label='Train Loss')
        ax2.plot(self.history.history['val_loss'], label='Val Loss')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Loss')
        ax2.set_title('Model Loss')
        ax2.legend()
        ax2.grid(True)

        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Training history plot saved to {save_path}")
        plt.close()

    def save_model(self, model_path='recyclable_classifier.h5'):
        """
        Save trained model

        Args:
            model_path: Path to save model
        """
        self.model.save(model_path)
        print(f"Model saved to {model_path}")

        # Save model info
        info = {
            'num_classes': self.num_classes,
            'img_size': self.img_size,
            'categories': self.categories,
            'total_params': self.model.count_params()
        }

        info_path = model_path.replace('.h5', '_info.json')
        with open(info_path, 'w') as f:
            json.dump(info, f, indent=2)
        print(f"Model info saved to {info_path}")

    def print_model_summary(self):
        """Print model architecture summary"""
        print("\n" + "="*60)
        print("MODEL SUMMARY")
        print("="*60)
        self.model.summary()
        print("="*60)
        print(f"Total parameters: {self.model.count_params():,}")
        print(f"Model size (estimated): {self.model.count_params() * 4 / 1024 / 1024:.2f} MB")
        print("="*60)


def main():
    """Main training pipeline"""

    print("="*60)
    print("EDGE AI PROTOTYPE - RECYCLABLE ITEM CLASSIFIER")
    print("="*60)

    # Create output directory
    os.makedirs('models', exist_ok=True)
    os.makedirs('plots', exist_ok=True)

    # Initialize classifier
    classifier = RecyclableClassifier(num_classes=6, img_size=224)

    # Create model
    print("\nCreating MobileNetV2-based model...")
    classifier.create_model()
    classifier.print_model_summary()

    # Create synthetic dataset
    # In production, replace with real recyclable item images from:
    # - Kaggle: "Garbage Classification Dataset"
    # - Custom collected images
    X_train, y_train, X_test, y_test = classifier.create_synthetic_dataset(
        samples_per_class=200
    )

    # Train model
    history = classifier.train(
        X_train, y_train,
        X_test, y_test,
        epochs=10,
        batch_size=32
    )

    # Evaluate model
    test_loss, test_accuracy = classifier.evaluate(X_test, y_test)

    # Plot training history
    classifier.plot_training_history('plots/training_history.png')

    # Save model
    classifier.save_model('models/recyclable_classifier.h5')

    # Print final results
    print("\n" + "="*60)
    print("TRAINING COMPLETE")
    print("="*60)
    print(f"Final Test Accuracy: {test_accuracy*100:.2f}%")
    print(f"Model saved to: models/recyclable_classifier.h5")
    print(f"Ready for TensorFlow Lite conversion!")
    print("="*60)

    return classifier


if __name__ == "__main__":
    classifier = main()
