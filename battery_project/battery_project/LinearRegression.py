

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error


def load_data(data_path):
    """
    Load battery dataset from CSV or Excel file.

    Args:
        data_path: Path to the dataset file (.csv or .xlsx)

    Returns:
        data: NumPy array of features and target (U1-U21 + SOH)
        headers: List of column names
    """
    if data_path.endswith('.xlsx') or data_path.endswith('.xls'):
        df = pd.read_excel(data_path, sheet_name="SOC ALL")
    else:
        df = pd.read_csv(data_path)

    df = df[(df["Pt"] == 5) & (df["SOC"].between(5, 50))].copy()

    u_columns = [f"U{i}" for i in range(1, 22)]

    headers = u_columns + ["SOH"]
    data = df[headers].values

    return data, headers


def train_data(X, y, test_size=0.2, random_state=42):
    """
    Train a linear regression model on battery data.

    Args:
        X: Feature matrix (voltages U1-U21)
        y: Target vector (SOH values)
        test_size: Proportion of data for testing (default 0.2)
        random_state: Random seed for reproducibility (default 42)

    Returns:
        model: Trained LinearRegression model
        split_data: Tuple of (X_train, X_test, y_train, y_test)
    """
    # Split data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )

    # Create and train the model
    model = LinearRegression()
    model.fit(X_train, y_train)

    # Calculate metrics for validation
    y_pred = model.predict(X_test)
    r2 = r2_score(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)

    print(f"Model Training Complete:")
    print(f"  R² Score: {r2:.4f}")
    print(f"  MSE: {mse:.6f}")
    print(f"  MAE: {mae:.6f}")

    return model, (X_train, X_test, y_train, y_test)
