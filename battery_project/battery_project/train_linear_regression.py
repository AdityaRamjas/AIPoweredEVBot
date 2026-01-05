# Importing libraries
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

def main():
    current_folder = os.path.dirname(__file__)
    data_path = os.path.join(current_folder, "PulseBat Dataset.xlsx")

    #Loading Excel Sheet
    df = pd.read_excel(data_path, sheet_name="SOC ALL")

    #Filtering Rows keep only comparable operating points (Pt=5 pulses; SOC 5..50%)
    df = df[(df["Pt"] == 5) & (df["SOC"].between(5, 50))].copy()
    # Columns of the 21 battery battery cells
    u_columns = [f"U{i}" for i in range(1,22)]

    # X values (voltages) input
    X = df[u_columns].values

    # Y values (SOH) output
    y = df["SOH"].values

    # Splits data into training and testing sets, 80/20 standard practice
    X_train, X_test, y_train, y_test = train_test_split(X,y, test_size=0.2, random_state=42)

    model = LinearRegression()

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    r2 = r2_score(y_test, y_pred)

    mse = mean_squared_error(y_test, y_pred)

    mae = mean_absolute_error(y_test, y_pred)

    print("----- Linear Regression Results -----")
    print(f"R squared Score: {r2:.4f}")
    print(f"MSE: {mse:.6f}")
    print(f"MAE: {mae:.6f}")

    results_folder = os.path .join(current_folder, "results")
    os.makedirs(results_folder, exist_ok=True)

    user_input = input("Enter SOH threshold for classification (default = 0.6): ")
    try:
        threshold = float(user_input) if user_input.strip() != "" else 0.6
    except ValueError:
        print("Invalid input; using default threshold of 0.6")
        threshold = 0.6

    battery_status = ["Healthy" if value >= threshold else "Unhealthy" for value in y_pred]

    print("\nBattery Classification Summary:")
    print(f"Threshold used: {threshold}")
    print(f"Number of Healthy predictions: {battery_status.count('Healthy')}")
    print(f"Number of Unhealthy predictions: {battery_status.count('Unhealthy')}")

    results_table = pd.DataFrame({
        "Actual SOH": y_test,
        "Predicted SOH": y_pred,
        "Status": battery_status
    })

    results_table.to_csv(os.path.join(results_folder, "battery_classification.csv"), index=False)
    print("Classification results saved as 'battery_classification.csv' in the results folder.")


    metrics_path = os.path.join(results_folder, "metrics.txt")
    with open(metrics_path, "w") as f:
        f.write(f"R squared Score: {r2:.4f}\n")
        f.write(f"MSE: {mse:.6f}\n")
        f.write(f"MAE: {mae:.6f}\n")

    plt.scatter(y_test, y_pred)
    plt.xlabel("Actual SOH")
    plt.ylabel("Predicted SOH")
    plt.title("Predicted vs Actual SOH (Linear Regression)")
    plt.plot([min(y_test), max(y_test),], [min(y_test), max(y_test)], color="red")

    plot_path = os.path.join(results_folder, "pred_vs_actual.png")
    plt.savefig(plot_path)
    plt.close()

    print("\nAll results saved in the 'results' folder!")

if __name__ == "__main__":
    main()