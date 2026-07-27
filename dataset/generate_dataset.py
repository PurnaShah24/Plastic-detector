"""
generate_dataset.py
--------------------
Generates a synthetic-but-realistic NIR sensor reading dataset for four
plastic types (PP, HDPE, LDPE, PLA) based on the value ranges observed
from real hardware sampling.

The distributions are modeled as truncated Gaussians centered within each
plastic's observed range so that the bulk of samples cluster near the
real hardware readings while still covering the full suggested range.

Output:
    plastic_dataset_500.csv  (500 rows: 125 samples per class)
"""

import numpy as np
import pandas as pd
import os

# Reproducibility
np.random.seed(42)

SAMPLES_PER_CLASS = 125

# (low, high, mean, std) — mean/std chosen so ~99% of samples fall in range
PLASTIC_RANGES = {
    "PP":   {"low": 3600, "high": 3830, "mean": 3700, "std": 55},
    "HDPE": {"low": 1860, "high": 2050, "mean": 1955, "std": 40},
    "LDPE": {"low": 2360, "high": 2600, "mean": 2480, "std": 50},
    "PLA":  {"low": 2750, "high": 2950, "mean": 2850, "std": 45},
}


def generate_samples(low: float, high: float, mean: float, std: float, n: int) -> np.ndarray:
    """
    Generate n samples from a normal distribution, clipped to [low, high].

    Args:
        low: minimum allowed sensor value
        high: maximum allowed sensor value
        mean: center of the distribution
        std: standard deviation of the distribution
        n: number of samples to generate

    Returns:
        numpy array of integer sensor values
    """
    values = np.random.normal(loc=mean, scale=std, size=n)
    values = np.clip(values, low, high)
    return np.round(values).astype(int)


def main():
    rows = []
    for plastic_type, cfg in PLASTIC_RANGES.items():
        values = generate_samples(cfg["low"], cfg["high"], cfg["mean"], cfg["std"], SAMPLES_PER_CLASS)
        for v in values:
            rows.append({"sensor_value": int(v), "plastic_type": plastic_type})

    df = pd.DataFrame(rows)
    # Shuffle rows so classes are not grouped together
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plastic_dataset_500.csv")
    df.to_csv(output_path, index=False)
    print(f"Dataset generated: {output_path}")
    print(df["plastic_type"].value_counts())


if __name__ == "__main__":
    main()
