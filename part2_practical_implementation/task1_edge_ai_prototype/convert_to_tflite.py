"""
Edge AI Prototype - TensorFlow Lite Conversion
Task: Convert trained model to TensorFlow Lite format for edge deployment
Author: AI Week 6 Assignment
"""

import tensorflow as tf
import numpy as np
import os
import json

class TFLiteConverter:
    """
    Convert Keras model to TensorFlow Lite format
    Optimized for edge device deployment with quantization
    """

    def __init__(self, model_path='models/recyclable_classifier.h5'):
        """
        Initialize converter

        Args:
            model_path: Path to trained Keras model
        """
        self.model_path = model_path
        self.model = None
        self.tflite_model = None
        self.tflite_quant_model = None

    def load_model(self):
        """Load trained Keras model"""
        print(f"Loading model from {self.model_path}...")
        self.model = tf.keras.models.load_model(self.model_path)
        print("Model loaded successfully!")
        return self.model

    def convert_to_tflite(self, output_path='models/recyclable_classifier.tflite'):
        """
        Convert to TensorFlow Lite format (Float32)

        Args:
            output_path: Path to save TFLite model

        Returns:
            TFLite model bytes
        """
        print("\nConverting to TensorFlow Lite (Float32)...")

        # Create TFLite converter
        converter = tf.lite.TFLiteConverter.from_keras_model(self.model)

        # Convert
        self.tflite_model = converter.convert()

        # Save model
        with open(output_path, 'wb') as f:
            f.write(self.tflite_model)

        # Get file size
        size_mb = len(self.tflite_model) / (1024 * 1024)
        print(f"✓ TFLite model saved to {output_path}")
        print(f"  Model size: {size_mb:.2f} MB")

        return self.tflite_model

    def convert_to_tflite_quantized(self,
                                     output_path='models/recyclable_classifier_quantized.tflite',
                                     representative_data=None):
        """
        Convert to TensorFlow Lite with quantization (Int8)
        Reduces model size and improves inference speed on edge devices

        Args:
            output_path: Path to save quantized TFLite model
            representative_data: Representative dataset for quantization calibration

        Returns:
            Quantized TFLite model bytes
        """
        print("\nConverting to TensorFlow Lite with Quantization (Int8)...")

        # Create TFLite converter
        converter = tf.lite.TFLiteConverter.from_keras_model(self.model)

        # Enable optimizations
        converter.optimizations = [tf.lite.Optimize.DEFAULT]

        # Set quantization to Int8
        converter.target_spec.supported_types = [tf.int8]

        # Representative dataset for calibration
        if representative_data is not None:
            def representative_dataset():
                for data in representative_data:
                    yield [data]

            converter.representative_dataset = representative_dataset

            # Enable full integer quantization
            converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
            converter.inference_input_type = tf.uint8
            converter.inference_output_type = tf.uint8

        # Convert
        self.tflite_quant_model = converter.convert()

        # Save model
        with open(output_path, 'wb') as f:
            f.write(self.tflite_quant_model)

        # Get file size
        size_mb = len(self.tflite_quant_model) / (1024 * 1024)
        compression_ratio = len(self.tflite_model) / len(self.tflite_quant_model)

        print(f"✓ Quantized TFLite model saved to {output_path}")
        print(f"  Model size: {size_mb:.2f} MB")
        print(f"  Compression ratio: {compression_ratio:.2f}x smaller")

        return self.tflite_quant_model

    def generate_representative_data(self, num_samples=100, img_size=224):
        """
        Generate representative data for quantization calibration

        Args:
            num_samples: Number of representative samples
            img_size: Image size

        Returns:
            Representative dataset
        """
        print(f"Generating {num_samples} representative samples for quantization...")

        representative_data = []
        for _ in range(num_samples):
            # Generate random image (in production, use real images)
            img = np.random.rand(1, img_size, img_size, 3).astype(np.float32)
            representative_data.append(img)

        print(f"✓ Generated {len(representative_data)} representative samples")
        return representative_data

    def compare_models(self):
        """
        Compare original and TFLite models

        Returns:
            Comparison dictionary
        """
        print("\n" + "="*60)
        print("MODEL COMPARISON")
        print("="*60)

        # Original model size
        original_size = os.path.getsize(self.model_path) / (1024 * 1024)

        # TFLite model sizes
        tflite_size = len(self.tflite_model) / (1024 * 1024)
        tflite_quant_size = len(self.tflite_quant_model) / (1024 * 1024)

        comparison = {
            'original_keras': {
                'size_mb': original_size,
                'format': 'Keras .h5',
                'device': 'Server/Desktop'
            },
            'tflite_float32': {
                'size_mb': tflite_size,
                'format': 'TFLite Float32',
                'device': 'Mobile/Edge (CPU)',
                'compression': f"{original_size / tflite_size:.2f}x"
            },
            'tflite_int8': {
                'size_mb': tflite_quant_size,
                'format': 'TFLite Int8 Quantized',
                'device': 'Mobile/Edge (CPU/NPU)',
                'compression': f"{original_size / tflite_quant_size:.2f}x"
            }
        }

        print(f"\n{'Model Type':<25} {'Size (MB)':<12} {'Compression':<12} {'Target Device':<20}")
        print("-" * 69)
        print(f"{'Original Keras':<25} {original_size:<12.2f} {'1.00x':<12} {'Server/Desktop':<20}")
        print(f"{'TFLite Float32':<25} {tflite_size:<12.2f} {comparison['tflite_float32']['compression']:<12} {'Mobile/Edge (CPU)':<20}")
        print(f"{'TFLite Int8 Quantized':<25} {tflite_quant_size:<12.2f} {comparison['tflite_int8']['compression']:<12} {'Mobile/Edge (CPU/NPU)':<20}")
        print("="*60)

        # Save comparison
        with open('models/model_comparison.json', 'w') as f:
            json.dump(comparison, f, indent=2)

        return comparison

    def print_conversion_summary(self):
        """Print conversion summary"""
        print("\n" + "="*60)
        print("CONVERSION SUMMARY")
        print("="*60)
        print("✓ Model converted to TensorFlow Lite format")
        print("✓ Quantized version created for optimal edge deployment")
        print("\nBenefits of TFLite deployment:")
        print("  • Reduced model size (3-4x smaller)")
        print("  • Faster inference on edge devices")
        print("  • Lower memory footprint")
        print("  • Support for mobile/embedded devices")
        print("  • Hardware acceleration (GPU, NPU, Edge TPU)")
        print("\nDeployment targets:")
        print("  • Smartphones (Android/iOS)")
        print("  • Raspberry Pi")
        print("  • Arduino (with TFLite Micro)")
        print("  • Edge TPU devices")
        print("  • Microcontrollers")
        print("="*60)


def main():
    """Main conversion pipeline"""

    print("="*60)
    print("TENSORFLOW LITE CONVERSION")
    print("="*60)

    # Check if model exists
    model_path = 'models/recyclable_classifier.h5'
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        print("Please run train_model.py first to train the model")
        return

    # Initialize converter
    converter = TFLiteConverter(model_path)

    # Load model
    converter.load_model()

    # Convert to TFLite (Float32)
    converter.convert_to_tflite('models/recyclable_classifier.tflite')

    # Generate representative data for quantization
    representative_data = converter.generate_representative_data(
        num_samples=100,
        img_size=224
    )

    # Convert to TFLite with quantization (Int8)
    converter.convert_to_tflite_quantized(
        'models/recyclable_classifier_quantized.tflite',
        representative_data=representative_data
    )

    # Compare models
    comparison = converter.compare_models()

    # Print summary
    converter.print_conversion_summary()

    print("\n✓ Conversion complete!")
    print("  Files created:")
    print("    • models/recyclable_classifier.tflite (Float32)")
    print("    • models/recyclable_classifier_quantized.tflite (Int8)")
    print("    • models/model_comparison.json")

    return converter


if __name__ == "__main__":
    converter = main()
