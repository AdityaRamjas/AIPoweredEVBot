# Battery SOH Integration - Complete Setup Guide

## 🎯 What This Does

This project integrates your **Linear Regression model** with **Google Gemini AI** to create an intelligent battery health analysis system. The AI can:
- Analyze battery cell voltage charts visually
- Identify weak cells
- Provide technical recommendations
- Answer questions about battery health

---

## 📁 Your Files

You have these files in your project folder:

```
battery_project/
├── LinearRegression.py              ← NEW: The bridge module
├── battery_ai_chatbot.py            ← Your AI chatbot (updated)
├── train_linear_regression.py       ← Your original training script
├── PulseBatDataset(2).xlsx          ← Your dataset
└── test_integration.py              ← Test script
```

---

## 🔧 The Problem & Solution

### **What Was Wrong:**
Your `battery_ai_chatbot.py` tried to import:
```python
from LinearRegression import load_data, train_data
```

But you only had `train_linear_regression.py`, which was a **standalone script**, not a **module** with exportable functions.

### **The Solution:**
I created `LinearRegression.py` - a proper Python module that:
1. Exports `load_data()` and `train_data()` functions
2. Handles both CSV and Excel files
3. Returns data in the format your AI code expects

---

## ✅ Installation

### Step 1: Install Required Packages
```bash
pip install pandas numpy matplotlib pillow scikit-learn openpyxl google-genai
```

Or if using pip3:
```bash
pip3 install pandas numpy matplotlib pillow scikit-learn openpyxl google-genai
```

### Step 2: Get a Gemini API Key
1. Go to https://aistudio.google.com/
2. Sign in with your Google account
3. Click "Get API Key"
4. Copy your API key

### Step 3: Set Your API Key (Optional)
```bash
export GEMINI_API_KEY="AIzaSyDd5ShjbdqC_2JWuEu-KxwbEgPHxBnanfE"
```
Or you can enter it when the program asks.

---

## 🚀 Usage

### Option 1: Test the Integration
Verify everything works:
```bash
python test_integration.py
```

Expected output:
```
✓ Data loaded: 670 samples, 22 columns
✓ Features shape: (670, 21)
✓ Target shape: (670,)
Model Training Complete:
  R² Score: 0.6561
  MSE: 0.001498
  MAE: 0.030275
✓ Integration successful!
```

### Option 2: Run Your Original Training Script
Your original script still works:
```bash
python train_linear_regression.py
```

### Option 3: Run the AI Chatbot
The full interactive experience:
```bash
python battery_ai_chatbot.py
```

**Interactive Commands:**
- Type `check` or `analyze` → Analyzes a random battery with AI vision
- Type any question → Get AI-powered answers
- Type `exit` → Quit

**Example Session:**
```
You: check
Assistant: [Generates voltage chart and analyzes it]
Based on the image, cells U14 and U16 show significantly lower 
voltages compared to the average. The predicted SOH is 0.8234, 
which is above the threshold of 0.6, indicating a HEALTHY battery.

Recommendation: Monitor cells U14 and U16 for potential balancing.

You: What causes battery degradation?
Assistant: [Provides detailed technical explanation]

You: exit
Goodbye!
```

---

## 🔍 How It Works

### The Integration Flow:

1. **Import Module** (`battery_ai_chatbot.py` line 13):
   ```python
   from LinearRegression import load_data, train_data
   ```

2. **Load Dataset** (line 104):
   ```python
   data, headers = load_data(data_path)
   X = data[:, :-1]  # Features U1-U21
   y = data[:, -1]   # Target SOH
   ```

3. **Train Model** (line 108):
   ```python
   model, (X_train, X_test, y_train, y_test) = train_data(X, y)
   ```

4. **Make Predictions** (line 171):
   ```python
   pred_soh = model.predict(sample_voltages.reshape(1, -1))[0]
   ```

5. **Generate Visualization** (line 174):
   ```python
   image_path = generate_voltage_plot(sample_voltages, pred_soh, threshold)
   ```

6. **Send to AI** (line 190):
   ```python
   response = client.models.generate_content(
       model="gemini-2.5-flash",
       contents=[analysis_prompt, pil_image]
   )
   ```

---

## 📊 What's in LinearRegression.py

### Function 1: `load_data(data_path)`
**Purpose:** Load and preprocess battery data

**What it does:**
- Detects file type (CSV or Excel)
- Loads from the "SOC ALL" sheet
- Filters data (Pt=5, SOC 5-50%)
- Returns NumPy array with U1-U21 and SOH

**Returns:**
- `data`: NumPy array (670, 22)
- `headers`: List of column names

### Function 2: `train_data(X, y)`
**Purpose:** Train linear regression model

**What it does:**
- Splits data 80/20 (train/test)
- Trains LinearRegression model
- Calculates R², MSE, MAE
- Prints metrics

**Returns:**
- `model`: Trained sklearn LinearRegression
- `(X_train, X_test, y_train, y_test)`: Split datasets

---

## 🎓 Understanding the Code

### Why This Integration Works:

**Before:** Two separate systems
```
train_linear_regression.py  (standalone)
         ❌ No connection
battery_ai_chatbot.py       (needs functions)
```

**After:** Connected system
```
LinearRegression.py         (module with functions)
         ↓
         ├─→ train_linear_regression.py (can import it)
         └─→ battery_ai_chatbot.py      (can import it)
```

### Key Changes Made:

1. **Created reusable functions** instead of inline code
2. **Added Excel support** (your dataset is .xlsx)
3. **Standardized return format** (model + split data)
4. **Updated file search** to include your filename

---

## 🐛 Troubleshooting

### Error: "LinearRegression.py not found"
**Solution:** Make sure all files are in the same folder:
```bash
ls -la
# Should show:
# - LinearRegression.py
# - battery_ai_chatbot.py
# - PulseBatDataset(2).xlsx
```

### Error: "Dataset not found"
**Solution:** The chatbot looks for these filenames:
- `PulseBat Dataset.csv`
- `PulseBatDataset(2).xlsx`
- `PulseBat Dataset.xlsx`

Rename your file to match one of these.

### Error: "No module named 'google.genai'"
**Solution:** Install the package:
```bash
pip install google-genai
```

### Error: "API Key required"
**Solution:** Either:
- Set environment variable: `export GEMINI_API_KEY="your_key"`
- Or enter it when prompted

---

## 📈 Model Performance

Your model achieves:
- **R² Score: 0.6561** (explains 65.61% of variance)
- **MSE: 0.001498** (very low error)
- **MAE: 0.030275** (average error ~3%)

This is good performance for battery SOH prediction!

---

## 🎉 What You Can Do Now

1. ✅ Train your model with `train_linear_regression.py`
2. ✅ Use the AI chatbot with `battery_ai_chatbot.py`
3. ✅ Import functions in your own scripts:
   ```python
   from LinearRegression import load_data, train_data
   ```
4. ✅ Extend the system with new features

---

## 📝 Next Steps

### Ideas to Extend:
1. **Save the trained model** to avoid retraining:
   ```python
   import pickle
   pickle.dump(model, open('battery_model.pkl', 'wb'))
   ```

2. **Add more visualizations** in `generate_voltage_plot()`

3. **Create a web interface** with Flask or Streamlit

4. **Analyze real-time data** from battery sensors

---

## 💡 Key Takeaways

1. **Modules vs Scripts:** Scripts run once; modules export functions
2. **Function Design:** Return values should match what callers expect
3. **File Handling:** Support multiple formats (CSV, Excel)
4. **Integration:** Small bridge modules connect large systems

---

Need help? Check:
- Test with: `python test_integration.py`
- Your original training still works: `python train_linear_regression.py`
- Full AI system: `python battery_ai_chatbot.py`

Happy coding! 🔋⚡
