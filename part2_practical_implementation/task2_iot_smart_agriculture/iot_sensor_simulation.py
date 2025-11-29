"""
AI-Driven IoT Smart Agriculture - Sensor Simulation
Task: Simulate IoT sensors for smart agriculture system
Author: AI Week 6 Assignment
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import json
import os

class IoTSensorSimulator:
    """
    Simulate IoT sensors for smart agriculture
    Sensors: Soil Moisture, Temperature, Humidity, Light Intensity
    """

    def __init__(self, location="Farm Field 1", seed=42):
        """
        Initialize sensor simulator

        Args:
            location: Farm location identifier
            seed: Random seed for reproducibility
        """
        self.location = location
        self.seed = seed
        np.random.seed(seed)

        # Sensor specifications
        self.sensors = {
            'soil_moisture': {
                'unit': '%',
                'range': (0, 100),
                'optimal': (40, 60),
                'description': 'Soil moisture percentage'
            },
            'temperature': {
                'unit': '°C',
                'range': (10, 45),
                'optimal': (20, 30),
                'description': 'Ambient temperature'
            },
            'humidity': {
                'unit': '%',
                'range': (20, 100),
                'optimal': (50, 70),
                'description': 'Relative humidity'
            },
            'light_intensity': {
                'unit': 'lux',
                'range': (0, 100000),
                'optimal': (20000, 50000),
                'description': 'Light intensity'
            }
        }

    def generate_sensor_data(self, days=30, samples_per_day=24):
        """
        Generate synthetic sensor data

        Args:
            days: Number of days to simulate
            samples_per_day: Readings per day (hourly = 24)

        Returns:
            DataFrame with sensor readings
        """
        print(f"Generating sensor data for {days} days...")
        print(f"Samples per day: {samples_per_day} (every {24/samples_per_day:.1f} hours)")

        total_samples = days * samples_per_day
        start_date = datetime.now() - timedelta(days=days)

        # Generate timestamps
        timestamps = [start_date + timedelta(hours=i * 24/samples_per_day)
                     for i in range(total_samples)]

        # Generate sensor readings
        data = {
            'timestamp': timestamps,
            'soil_moisture': self._generate_soil_moisture(total_samples, samples_per_day),
            'temperature': self._generate_temperature(total_samples, samples_per_day),
            'humidity': self._generate_humidity(total_samples, samples_per_day),
            'light_intensity': self._generate_light_intensity(total_samples, samples_per_day)
        }

        df = pd.DataFrame(data)

        # Add derived features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['is_daytime'] = (df['hour'] >= 6) & (df['hour'] <= 18)

        # Add irrigation events (simulated)
        df['irrigation_event'] = self._generate_irrigation_events(df)

        # Add weather conditions
        df['weather_condition'] = self._classify_weather(df)

        print(f"✓ Generated {len(df)} sensor readings")

        return df

    def _generate_soil_moisture(self, n_samples, samples_per_day):
        """Generate soil moisture data with realistic patterns"""
        # Base moisture level
        base_moisture = 50

        # Daily pattern (decreases during day, irrigation at night)
        daily_pattern = np.tile(
            np.concatenate([
                np.linspace(0, -15, samples_per_day//2),  # Decrease during day
                np.linspace(-15, 0, samples_per_day//2)   # Recovery at night
            ]),
            n_samples // samples_per_day + 1
        )[:n_samples]

        # Weekly trend (gradual decrease, then irrigation)
        weekly_trend = np.concatenate([
            np.linspace(0, -20, n_samples//2),
            np.linspace(-20, 0, n_samples//2)
        ])

        # Random noise
        noise = np.random.normal(0, 3, n_samples)

        # Irrigation events (sudden increases)
        irrigation = np.zeros(n_samples)
        irrigation_days = np.random.choice(n_samples // samples_per_day, size=n_samples // (samples_per_day * 3))
        for day in irrigation_days:
            start_idx = day * samples_per_day
            irrigation[start_idx:start_idx + samples_per_day] = 20

        soil_moisture = base_moisture + daily_pattern + weekly_trend / 10 + noise + irrigation
        soil_moisture = np.clip(soil_moisture, 0, 100)

        return soil_moisture

    def _generate_temperature(self, n_samples, samples_per_day):
        """Generate temperature data with realistic diurnal patterns"""
        base_temp = 25

        # Daily pattern (cool at night, hot during day)
        hour_angles = np.tile(
            np.linspace(0, 2*np.pi, samples_per_day),
            n_samples // samples_per_day + 1
        )[:n_samples]

        daily_variation = 8 * np.sin(hour_angles - np.pi/2)  # Peak at afternoon

        # Seasonal trend
        seasonal_trend = 5 * np.sin(np.linspace(0, 2*np.pi, n_samples))

        # Random noise
        noise = np.random.normal(0, 1, n_samples)

        temperature = base_temp + daily_variation + seasonal_trend + noise
        temperature = np.clip(temperature, 10, 45)

        return temperature

    def _generate_humidity(self, n_samples, samples_per_day):
        """Generate humidity data (inversely related to temperature)"""
        base_humidity = 65

        # Daily pattern (high at night, low during day)
        hour_angles = np.tile(
            np.linspace(0, 2*np.pi, samples_per_day),
            n_samples // samples_per_day + 1
        )[:n_samples]

        daily_variation = -15 * np.sin(hour_angles - np.pi/2)  # Inverse of temp

        # Random noise
        noise = np.random.normal(0, 5, n_samples)

        humidity = base_humidity + daily_variation + noise
        humidity = np.clip(humidity, 20, 100)

        return humidity

    def _generate_light_intensity(self, n_samples, samples_per_day):
        """Generate light intensity data (zero at night, peak at noon)"""
        hour_angles = np.tile(
            np.linspace(0, 2*np.pi, samples_per_day),
            n_samples // samples_per_day + 1
        )[:n_samples]

        # Light only during day (6 AM to 6 PM)
        hours = np.tile(np.arange(samples_per_day), n_samples // samples_per_day + 1)[:n_samples]
        hours_in_day = hours * 24 / samples_per_day

        light_intensity = np.where(
            (hours_in_day >= 6) & (hours_in_day <= 18),
            50000 * np.sin(hour_angles - np.pi/2) ** 2,  # Peak at noon
            0
        )

        # Cloud cover variation
        cloud_factor = np.random.uniform(0.7, 1.0, n_samples)
        light_intensity = light_intensity * cloud_factor

        # Noise
        noise = np.random.normal(0, 1000, n_samples)
        light_intensity = np.clip(light_intensity + noise, 0, 100000)

        return light_intensity

    def _generate_irrigation_events(self, df):
        """Simulate irrigation events based on soil moisture"""
        irrigation = np.zeros(len(df))

        # Irrigate when soil moisture drops below 35%
        low_moisture_indices = df[df['soil_moisture'] < 35].index

        if len(low_moisture_indices) > 0:
            # Group consecutive low moisture readings
            irrigation[low_moisture_indices] = 1

        return irrigation

    def _classify_weather(self, df):
        """Classify weather conditions based on sensor data"""
        conditions = []

        for _, row in df.iterrows():
            if row['temperature'] > 32:
                condition = 'Hot'
            elif row['temperature'] < 15:
                condition = 'Cold'
            elif row['humidity'] > 80:
                condition = 'Humid'
            elif row['humidity'] < 40:
                condition = 'Dry'
            else:
                condition = 'Normal'

            conditions.append(condition)

        return conditions

    def save_data(self, df, filename='sensor_data.csv'):
        """
        Save sensor data to CSV

        Args:
            df: Sensor data DataFrame
            filename: Output filename
        """
        os.makedirs('data', exist_ok=True)
        filepath = f'data/{filename}'
        df.to_csv(filepath, index=False)
        print(f"✓ Sensor data saved to {filepath}")

    def generate_sensor_summary(self, df):
        """
        Generate summary statistics for sensors

        Args:
            df: Sensor data DataFrame

        Returns:
            Summary dictionary
        """
        summary = {}

        for sensor, specs in self.sensors.items():
            if sensor in df.columns:
                data = df[sensor]
                summary[sensor] = {
                    'mean': float(data.mean()),
                    'std': float(data.std()),
                    'min': float(data.min()),
                    'max': float(data.max()),
                    'unit': specs['unit'],
                    'optimal_range': specs['optimal'],
                    'in_optimal_range_pct': float(
                        ((data >= specs['optimal'][0]) & (data <= specs['optimal'][1])).mean() * 100
                    )
                }

        return summary

    def plot_sensor_data(self, df, save_path='plots/sensor_readings.png'):
        """
        Visualize sensor data

        Args:
            df: Sensor data DataFrame
            save_path: Path to save plot
        """
        os.makedirs('plots', exist_ok=True)

        fig, axes = plt.subplots(4, 1, figsize=(14, 10))

        sensors = ['soil_moisture', 'temperature', 'humidity', 'light_intensity']
        colors = ['blue', 'red', 'green', 'orange']

        for idx, (sensor, color) in enumerate(zip(sensors, colors)):
            ax = axes[idx]

            # Plot sensor data
            ax.plot(df['timestamp'], df[sensor], color=color, linewidth=1, alpha=0.7)

            # Plot optimal range
            specs = self.sensors[sensor]
            ax.axhline(specs['optimal'][0], color='gray', linestyle='--', alpha=0.5, label='Optimal Range')
            ax.axhline(specs['optimal'][1], color='gray', linestyle='--', alpha=0.5)
            ax.fill_between(df['timestamp'], specs['optimal'][0], specs['optimal'][1],
                           color=color, alpha=0.1)

            # Formatting
            ax.set_ylabel(f"{sensor.replace('_', ' ').title()}\n({specs['unit']})")
            ax.grid(True, alpha=0.3)
            ax.legend(loc='upper right')

            if idx == 0:
                ax.set_title(f'IoT Sensor Readings - {self.location}', fontsize=14, fontweight='bold')
            if idx == 3:
                ax.set_xlabel('Time')

        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✓ Sensor plot saved to {save_path}")
        plt.close()

    def plot_correlation_heatmap(self, df, save_path='plots/sensor_correlation.png'):
        """
        Plot correlation heatmap of sensor data

        Args:
            df: Sensor data DataFrame
            save_path: Path to save plot
        """
        os.makedirs('plots', exist_ok=True)

        # Select numeric columns
        numeric_cols = ['soil_moisture', 'temperature', 'humidity', 'light_intensity']
        corr = df[numeric_cols].corr()

        plt.figure(figsize=(8, 6))
        sns.heatmap(corr, annot=True, cmap='coolwarm', center=0,
                   square=True, linewidths=1, cbar_kws={"shrink": 0.8})
        plt.title('Sensor Data Correlation Matrix', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✓ Correlation heatmap saved to {save_path}")
        plt.close()

    def print_sensor_specs(self):
        """Print sensor specifications"""
        print("\n" + "="*70)
        print("IOT SENSOR SPECIFICATIONS")
        print("="*70)

        for sensor, specs in self.sensors.items():
            print(f"\n{sensor.replace('_', ' ').title()}:")
            print(f"  Description: {specs['description']}")
            print(f"  Unit: {specs['unit']}")
            print(f"  Range: {specs['range'][0]} - {specs['range'][1]} {specs['unit']}")
            print(f"  Optimal: {specs['optimal'][0]} - {specs['optimal'][1]} {specs['unit']}")

        print("="*70)


def main():
    """Main simulation pipeline"""

    print("="*70)
    print("IOT SMART AGRICULTURE - SENSOR SIMULATION")
    print("="*70)

    # Initialize simulator
    simulator = IoTSensorSimulator(location="Smart Farm - Field A", seed=42)

    # Print sensor specifications
    simulator.print_sensor_specs()

    # Generate sensor data (30 days, hourly readings)
    df = simulator.generate_sensor_data(days=30, samples_per_day=24)

    # Generate summary statistics
    summary = simulator.generate_sensor_summary(df)

    print("\n" + "="*70)
    print("SENSOR DATA SUMMARY")
    print("="*70)

    for sensor, stats in summary.items():
        print(f"\n{sensor.replace('_', ' ').title()}:")
        print(f"  Mean: {stats['mean']:.2f} {stats['unit']}")
        print(f"  Std Dev: {stats['std']:.2f} {stats['unit']}")
        print(f"  Range: {stats['min']:.2f} - {stats['max']:.2f} {stats['unit']}")
        print(f"  Optimal Range: {stats['optimal_range'][0]} - {stats['optimal_range'][1]} {stats['unit']}")
        print(f"  Time in Optimal Range: {stats['in_optimal_range_pct']:.1f}%")

    # Save data
    simulator.save_data(df, 'sensor_data.csv')

    # Save summary
    os.makedirs('data', exist_ok=True)
    with open('data/sensor_summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    print("✓ Sensor summary saved to data/sensor_summary.json")

    # Visualize data
    simulator.plot_sensor_data(df, 'plots/sensor_readings.png')
    simulator.plot_correlation_heatmap(df, 'plots/sensor_correlation.png')

    # Print irrigation recommendations
    print("\n" + "="*70)
    print("IRRIGATION RECOMMENDATIONS")
    print("="*70)

    low_moisture_count = (df['soil_moisture'] < 35).sum()
    optimal_moisture_count = ((df['soil_moisture'] >= 40) & (df['soil_moisture'] <= 60)).sum()

    print(f"  Total readings: {len(df)}")
    print(f"  Low moisture alerts (<35%): {low_moisture_count} ({low_moisture_count/len(df)*100:.1f}%)")
    print(f"  Optimal moisture (40-60%): {optimal_moisture_count} ({optimal_moisture_count/len(df)*100:.1f}%)")
    print(f"  Irrigation events simulated: {int(df['irrigation_event'].sum())}")

    print("\n" + "="*70)
    print("SIMULATION COMPLETE")
    print("="*70)
    print("\nGenerated files:")
    print("  • data/sensor_data.csv")
    print("  • data/sensor_summary.json")
    print("  • plots/sensor_readings.png")
    print("  • plots/sensor_correlation.png")
    print("\nNext step: Use this data to train crop yield prediction model")
    print("="*70)

    return simulator, df


if __name__ == "__main__":
    simulator, df = main()
