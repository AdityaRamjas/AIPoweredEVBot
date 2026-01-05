import os
import sys
import random
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from google import genai
from google.genai import types


try:
    from LinearRegression import load_data, train_data
except ImportError:
    print("\n[Error] LinearRegression.py not found!")
    print("Please ensure LinearRegression.py is in this folder.\n")
    sys.exit(1)


def generate_voltage_plot(voltages, predicted_soh, threshold):
    """
    Generates a bar chart of the 21 cell voltages and saves it as an image.
    """
    plt.figure(figsize=(10, 6))

    # Create bars
    cell_indices = np.arange(1, 22)  # U1 to U21
    bars = plt.bar(cell_indices, voltages, color='skyblue', edgecolor='navy')

    # Highlight the average line
    avg_voltage = np.mean(voltages)
    plt.axhline(y=avg_voltage, color='r', linestyle='--', label=f'Avg Voltage: {avg_voltage:.2f}V')

    plt.title(f"Battery Cell Voltages (U1-U21)\nPredicted SOH: {predicted_soh:.4f} (Threshold: {threshold})")
    plt.xlabel("Cell Number (U1 - U21)")
    plt.ylabel("Voltage Response")
    plt.xticks(cell_indices)
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.7)

    for bar, val in zip(bars, voltages):
        if val < avg_voltage * 0.95:
            bar.set_color('salmon')

    filename = "current_plot.png"
    plt.savefig(filename)
    plt.close()
    return filename
def main():
    print("--- Battery Pack SOH Assistant (Vision Edition) ---")
    print("University Project: Linear Regression + Image Analysis")
    print("-" * 60)

    api_key = os.environ.get("AIzaSyD0L9LZdYJ9u6UTR-U8sF2htzQASZijo-o")
    if not api_key:
        api_key = input("Enter your Gemini API Key: ").strip()

    if not api_key:
        print("Error: API Key is required.")
        return

    try:
        threshold_input = input("Set SOH Threshold (default 0.6): ").strip()
        SOH_THRESHOLD = float(threshold_input) if threshold_input else 0.6
    except ValueError:
        SOH_THRESHOLD = 0.6

    print(f" Configuration Set: Threshold = {SOH_THRESHOLD}")

    print("\n[System] Training Linear Regression Model...")
    try:
        script_dir = os.path.dirname(__file__)
        data_path = os.path.join(script_dir, "PulseBatDataset(2).xlsx")

        if not os.path.exists(data_path):
            print("[Error] Dataset not found at:")
            print(f"  {data_path}")
            return

        data, headers = load_data(data_path)
        X = data[:, :-1]
        y = data[:, -1]

        model, (X_train, X_test, y_train, y_test) = train_data(X, y)
        print("[System] Model Trained!")

    except Exception as e:
        print(f"[Error] Training failed: {e}")
        return

    try:
        client = genai.Client(api_key=api_key)
        ai_model = "gemini-2.5-flash"
    except Exception as e:
        print(f"[Error] Connection failed: {e}")
        return

    # --- 4. SYSTEM PROMPT ---
    system_instruction = f"""
    You are an expert Battery Analyst for a university project.

    YOUR ROLE:
    1. Receive an image of battery cell voltages (U1-U21).
    2. Receive the calculated SOH (State of Health) and the Threshold.
    3. Analyze the image to identify which specific cells (bars in the chart) are "weak" (lower voltage than others).
    4. Explain to the user if the battery is Healthy or Unhealthy based on the SOH vs Threshold ({SOH_THRESHOLD}).
    5. Provide a technical recommendation (e.g., "Recycle," "Reuse," "Balance Cell U14").
    6. For general questions, provide detailed, insightful, and engineering-grade answers. Avoid being too brief.

    Keep answers concise, professional, and helpful for engineering students.
    """

    print("\n" + "=" * 60)
    print(" VISUAL CHATBOT READY")
    print(" - Type 'check' or 'analyze' to simulate a battery test.")
    print(" - Type 'exit' to quit.")
    print("=" * 60 + "\n")

    chat_history = []

    # --- 5. CHAT LOOP ---
    while True:
        try:
            user_input = input("You: ").strip()

            if user_input.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break

            if not user_input:
                continue

            print("Assistant: ", end="", flush=True)

            if "check" in user_input.lower():
                idx = random.randint(0, len(X_test) - 1)
                sample_voltages = X_test[idx]
                actual_soh = y_test[idx]

                pred_soh = model.predict(sample_voltages.reshape(1, -1))[0]

                image_path = generate_voltage_plot(sample_voltages, pred_soh, SOH_THRESHOLD)

                analysis_prompt = f"""
                Analyze this battery pack data.
                - Predicted SOH: {pred_soh:.4f}
                - Threshold: {SOH_THRESHOLD}
                - Actual SOH (Ground Truth): {actual_soh:.4f}

                Look at the attached image. Which cells are deviations? Is this battery healthy?
                """

                pil_image = Image.open(image_path)

                response = client.models.generate_content(
                    model=ai_model,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction
                    ),
                    contents=[analysis_prompt, pil_image]
                )

                print(response.text)

                chat_history.append({"role": "user", "content": user_input})
                chat_history.append({"role": "model", "content": response.text})

            else:
                response = client.models.generate_content(
                    model=ai_model,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction
                    ),
                    contents=[user_input]
                )
                print(response.text)
                chat_history.append({"role": "user", "content": user_input})
                chat_history.append({"role": "model", "content": response.text})

            print("-" * 20)

        except Exception as e:
            print(f"\n[Error]: {e}")


if __name__ == "__main__":
    main()