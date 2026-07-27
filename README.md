# 🔬 Handheld Plastic Detector using NIR Spectroscopy

A complete software stack for a handheld Near-Infrared (NIR) spectroscopy
device that identifies plastic type — **PP, HDPE, LDPE, or PLA** — from a
single processed sensor reading, using a Random Forest classifier and a
modern dark-themed desktop GUI.

> This repository covers the **software** side of the capstone project
> only. The hardware (NIR LEDs, spectrometer/NIR sensor, ADC, ESP32) was
> built and provided by the hardware team.

---

## 📖 Project Overview

Plastic sorting is a major bottleneck in recycling. Different plastics
(PP, HDPE, LDPE, PLA) reflect near-infrared light differently, producing
a distinct sensor signature. This project takes that single processed
NIR sensor reading from the hardware and classifies it into one of the
four plastic types in real time, displaying the result on a clean,
modern desktop interface.

**End-to-end pipeline:**

```
Plastic Sample → NIR Hardware → Sensor Reading → Python Backend
              → Random Forest Model → Prediction → Modern GUI → Plastic Type
```

See [`workflow.png`](workflow.png) for the visual diagram.

---

## 🎯 Objectives

- Classify handheld NIR sensor readings into **PP, HDPE, LDPE, PLA**.
- Build a modular, well-documented Python backend that works with both
  real ESP32 hardware (via serial) and a simulator (no hardware needed).
- Train and rigorously compare multiple ML algorithms, and justify the
  final choice of **Random Forest**.
- Deliver a modern, professional CustomTkinter desktop GUI.

---

## 🛠 Tech Stack

| Layer          | Technology                          |
|----------------|--------------------------------------|
| Language        | Python 3.10+                        |
| Data handling   | Pandas, NumPy                       |
| Machine Learning| Scikit-Learn, Joblib                |
| Visualization   | Matplotlib                          |
| GUI             | CustomTkinter                       |
| Hardware I/O    | PySerial                            |

---

## 📁 Folder Structure

```
PlasticDetector/
│
├── dataset/
│   ├── generate_dataset.py       # Synthetic dataset generator
│   └── plastic_dataset_500.csv   # 500-sample dataset (125 per class)
│
├── model/
│   ├── train_random_forest.py    # Trains the FINAL production model
│   ├── compare_models.py         # Compares 5 algorithms
│   ├── predictor.py              # Low-level inference wrapper
│   ├── preprocessing.py          # Shared data loading/encoding
│   ├── model.pkl                 # Trained Random Forest (Joblib)
│   ├── label_encoder.pkl         # Fitted LabelEncoder (Joblib)
│   └── metrics/                  # Confusion matrix, feature importance, JSON metrics
│
├── backend/
│   ├── app.py                    # Backend facade used by the GUI
│   ├── serial_reader.py          # Real serial reader + hardware simulator
│   ├── predictor.py              # Application-facing prediction service
│   └── utils.py                  # Validation, history export, helpers
│
├── frontend/
│   ├── main.py                   # GUI entry point
│   ├── ui.py                     # CustomTkinter UI components
│   ├── theme.py                  # Colors, fonts, styling constants
│   └── assets/                   # (icons/images, optional)
│
├── generate_workflow_diagram.py  # Regenerates workflow.png
├── requirements.txt
├── README.md
└── workflow.png
```

---

## 🧪 How the Dataset Was Generated

Real hardware samples were collected for PP, HDPE, and LDPE during
testing. Using those observed ranges as a reference:

| Plastic | Observed/Suggested Range |
|---------|---------------------------|
| PP      | 3600 – 3830               |
| HDPE    | 1860 – 2050               |
| LDPE    | 2360 – 2600                |
| PLA     | 2750 – 2950 (estimated)    |

`dataset/generate_dataset.py` draws 125 samples per class from a
**truncated normal distribution** centered inside each range (so most
values cluster near realistic hardware readings, with natural variation
toward the edges), producing `plastic_dataset_500.csv` — 500 rows total,
perfectly balanced across the four classes.

Regenerate the dataset at any time:

```bash
cd dataset
python generate_dataset.py
```

---

## 🚀 How to Train the Model

1. Install dependencies (see below).
2. Train the final Random Forest model:

```bash
cd model
python train_random_forest.py
```

This will:
- Load `plastic_dataset_500.csv`
- Split into train/test (80/20, stratified)
- Train a `RandomForestClassifier(n_estimators=200)`
- Print Accuracy, Precision, Recall, F1 Score, Classification Report, Confusion Matrix
- Save `model.pkl` and `label_encoder.pkl`
- Save `metrics/confusion_matrix.png`, `metrics/feature_importance.png`, and `metrics/random_forest_metrics.json`

**Achieved results on the held-out test set:**

| Metric    | Score  |
|-----------|--------|
| Accuracy  | 100%   |
| Precision | 100%   |
| Recall    | 100%   |
| F1 Score  | 100%   |

> Because the four plastic types occupy clearly separated sensor-value
> ranges, the test set is perfectly separable — this is expected given
> the physical properties being modeled, not a sign of data leakage.

---

## 🔍 Model Comparison

`model/compare_models.py` trains and evaluates **five** algorithms on the
same train/test split: Decision Tree, KNN, SVM, Logistic Regression, and
Random Forest — comparing Accuracy, Precision, Recall, F1 Score,
Confusion Matrix, Training Time, and Prediction Time.

```bash
cd model
python compare_models.py
```

Sample comparison table (your exact numbers may vary slightly by run):

| Model               | Accuracy | Precision | Recall | F1 Score | Train Time (s) | Predict Time (s) |
|----------------------|----------|-----------|--------|----------|-----------------|--------------------|
| Decision Tree        | 1.000    | 1.000     | 1.000  | 1.000    | ~0.002          | ~0.0002            |
| KNN                  | 1.000    | 1.000     | 1.000  | 1.000    | ~0.002          | ~0.003             |
| SVM                  | 1.000    | 1.000     | 1.000  | 1.000    | ~0.006          | ~0.0006            |
| Logistic Regression  | 1.000    | 1.000     | 1.000  | 1.000    | ~0.008          | ~0.0002            |
| **Random Forest**    | **1.000**| **1.000** | **1.000**| **1.000**| ~0.34          | ~0.017             |

### ✅ Why Random Forest?

All five models achieve near-perfect accuracy on this dataset because
the plastic classes are well separated by sensor value. However,
Random Forest is selected as the **final production model** because:

- **Robustness to noise:** real hardware readings drift and have sensor
  noise; an ensemble of trees generalizes better than a single Decision
  Tree, which can overfit to exact training thresholds.
- **No feature scaling required:** unlike KNN, SVM, and Logistic
  Regression, tree-based models are insensitive to the input scale —
  important since the hardware may need recalibration over time.
- **Resistant to overfitting on boundary cases:** bagging across many
  trees smooths out the class-boundary decisions, which matters near
  the edges of each plastic's observed range (e.g. HDPE/LDPE readings
  that drift close together).
- **Built-in feature importance & confidence scores:** useful for
  explaining predictions and for future multi-feature expansion
  (e.g. adding multiple wavelengths).

> **"Random Forest selected because it provides the best overall balance
> of accuracy, robustness, and generalization for this dataset."**

---

## 🖥 How to Run the Application

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Train the model (if `model/model.pkl` doesn't exist yet)

```bash
cd model
python train_random_forest.py
cd ..
```

### 3. Launch the GUI

```bash
cd frontend
python main.py
```

By default, the app runs with `use_simulator=True` in
`frontend/main.py`, so it works immediately **without any hardware**
connected — the simulator (`backend/serial_reader.py ->
FakeSerialSimulator`) generates realistic sensor readings for demos and
development.

### 4. Connect real ESP32 hardware

In `frontend/main.py`, change:

```python
self.backend = PlasticDetectorApp(use_simulator=True)
```

to:

```python
self.backend = PlasticDetectorApp(use_simulator=False, serial_port="COM3")
# e.g. "/dev/ttyUSB0" on Linux/macOS
```

The ESP32 firmware is expected to send one numeric sensor reading per
line over serial (e.g. `2475\n`).

---

## 🖼 Application Layout

```
----------------------------------
   Plastic Detector using NIR
----------------------------------
Hardware Status        🟢 Connected

Sensor Reading
[      2475       ]   [ Read From Hardware ]

Prediction                     Confidence
   LDPE                          98.76%

Prediction History
  2475  →  LDPE
  1910  →  HDPE
  3672  →  PP
  2845  →  PLA

[ 🔍 Predict ] [ 🗑 Clear ] [ 📤 Export History ]
----------------------------------
```

Color coding: **PP = Blue · HDPE = Green · LDPE = Orange · PLA = Purple**

---

## 📸 Screenshots

_Add screenshots of the running application here:_

- `frontend/assets/screenshot_main.png` — Main dashboard
- `frontend/assets/screenshot_history.png` — Prediction history + export

---

## 🔮 Future Improvements

- Multi-wavelength sensing (multiple NIR features instead of a single value) for higher class separation on ambiguous samples.
- On-device calibration routine to auto-correct for sensor drift over time.
- Expand the plastic library (PET, PS, PVC, ABS) as more hardware samples become available.
- Cloud logging / dashboard for aggregate recycling-facility analytics.
- Auto-reconnect and live-streaming mode for continuous scanning instead of single-shot reads.
- Package the GUI as a standalone executable (PyInstaller) for field deployment on the handheld device.

---

## 📄 License

This project was developed as part of an engineering capstone project.
