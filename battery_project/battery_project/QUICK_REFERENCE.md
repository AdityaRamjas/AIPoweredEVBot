# Quick Reference Card

## 🚀 Get Started in 3 Steps

### 1. Install Dependencies
```bash
pip install pandas numpy matplotlib pillow scikit-learn openpyxl google-genai
```

### 2. Test Integration
```bash
python test_integration.py
```

### 3. Run AI Chatbot
```bash
export GEMINI_API_KEY="your_key"
python battery_ai_chatbot.py
```

---

## 📂 File Structure

```
battery_project/
├── LinearRegression.py              ← The bridge module (NEW)
├── battery_ai_chatbot.py            ← AI chatbot (updated)
├── train_linear_regression.py       ← Original training script
├── PulseBatDataset(2).xlsx          ← Dataset
├── test_integration.py              ← Test script
├── SETUP_GUIDE.md                   ← Full documentation
└── QUICK_REFERENCE.md               ← This file
```

---

## 🔑 Key Functions

### LinearRegression.py

```python
from LinearRegression import load_data, train_data

# Load data
data, headers = load_data('PulseBatDataset(2).xlsx')
X = data[:, :-1]  # Features
y = data[:, -1]   # Target

# Train model
model, (X_train, X_test, y_train, y_test) = train_data(X, y)

# Make prediction
prediction = model.predict(sample.reshape(1, -1))[0]
```

---

## 💬 Chatbot Commands

| Command | Action |
|---------|--------|
| `check` | Analyze a random battery sample |
| `analyze` | Same as check |
| `test` | Same as check |
| Any question | Get AI-powered answer |
| `exit` | Quit the program |

---

## 📊 Expected Performance

- **R² Score:** 0.6561
- **MSE:** 0.001498
- **MAE:** 0.030275
- **Dataset:** 670 samples, 21 features

---

## 🐛 Common Issues

| Problem | Solution |
|---------|----------|
| Module not found | All .py files must be in same folder |
| Dataset not found | Use filename: `PulseBatDataset(2).xlsx` |
| API key error | Get key from https://aistudio.google.com/ |
| Import error | Install: `pip install google-genai` |

---

## 🎯 What Changed

**Before:**
- `train_linear_regression.py` was standalone
- AI chatbot couldn't import functions
- ❌ No integration

**After:**
- Created `LinearRegression.py` module
- Exports `load_data()` and `train_data()`
- ✅ Full integration

---

## 📖 More Info

See **SETUP_GUIDE.md** for:
- Detailed explanations
- Code walkthrough
- Troubleshooting
- Extension ideas
