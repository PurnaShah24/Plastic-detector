"""
preprocessing.py
-----------------
Shared preprocessing utilities used by training and inference code.

Keeping preprocessing in one place guarantees that the exact same steps
applied during training are applied during prediction, avoiding
train/serve skew.
"""

import os
import pandas as pd
from sklearn.preprocessing import LabelEncoder


def load_dataset(csv_path: str) -> pd.DataFrame:
    """
    Load the plastic sensor dataset from a CSV file.

    Args:
        csv_path: Path to the CSV file containing 'sensor_value' and
                   'plastic_type' columns.

    Returns:
        A pandas DataFrame with the loaded data.

    Raises:
        FileNotFoundError: If the CSV file does not exist.
        ValueError: If required columns are missing.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Dataset not found at: {csv_path}")

    df = pd.read_csv(csv_path)

    required_columns = {"sensor_value", "plastic_type"}
    if not required_columns.issubset(df.columns):
        raise ValueError(
            f"Dataset must contain columns {required_columns}, found {set(df.columns)}"
        )

    # Drop any rows with missing values to keep the pipeline robust
    df = df.dropna(subset=list(required_columns)).reset_index(drop=True)
    return df


def encode_labels(df: pd.DataFrame, label_column: str = "plastic_type") -> tuple:
    """
    Fit a LabelEncoder on the target column and return the encoded labels.

    Args:
        df: DataFrame containing the label column.
        label_column: Name of the column holding class labels.

    Returns:
        Tuple of (encoded_labels: np.ndarray, fitted LabelEncoder)
    """
    encoder = LabelEncoder()
    encoded = encoder.fit_transform(df[label_column])
    return encoded, encoder


def get_feature_matrix(df: pd.DataFrame, feature_column: str = "sensor_value"):
    """
    Extract the feature matrix (X) expected by scikit-learn estimators.

    Args:
        df: Source DataFrame.
        feature_column: Column name to use as the single feature.

    Returns:
        A 2D numpy array of shape (n_samples, 1).
    """
    return df[[feature_column]].values
