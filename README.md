# Age Detection System 👁️

A real-time **face detection & age prediction** application built with **OpenCV** and **Python**.

Uses pre-trained Deep Learning models (Caffe) to detect faces from images or a live webcam feed and predict the approximate age group of each detected person.

---

## 🎯 Features

- **Face Detection** — Detects one or more faces using a SSD-based DNN model
- **Age Prediction** — Estimates age range for each detected face
- **Image Upload** — Process any JPG / PNG / JPEG / BMP / WebP image
- **Live Webcam** — Real-time detection from your camera feed
- **Save Results** — Export annotated images with bounding boxes and age labels
- **Modern GUI** — Dark-themed, polished Tkinter interface

## 📊 Age Categories

| # | Range   |
|---|---------|
| 1 | 0-2     |
| 2 | 4-6     |
| 3 | 8-12    |
| 4 | 15-20   |
| 5 | 25-32   |
| 6 | 38-43   |
| 7 | 48-53   |
| 8 | 60-100  |

## 🛠️ Technology Stack

- **Python 3.8+**
- **OpenCV** (DNN module)
- **NumPy**
- **Pillow** (image display in Tkinter)
- **Tkinter** (built-in GUI)

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Download pre-trained models

```bash
python download_models.py
```

This downloads 4 files into the `models/` directory:
- `deploy.prototxt` & `res10_300x300_ssd_iter_140000.caffemodel` — Face detector
- `age_deploy.prototxt` & `age_net.caffemodel` — Age classifier

### 3. Run the application

```bash
python app.py
```

## 📁 Project Structure

```
Age Detection/
├── app.py               # GUI application (Tkinter)
├── age_detector.py      # Core detection engine
├── download_models.py   # Model downloader script
├── requirements.txt     # Python dependencies
├── README.md            # This file
└── models/              # Pre-trained model files (auto-created)
    ├── deploy.prototxt
    ├── res10_300x300_ssd_iter_140000.caffemodel
    ├── age_deploy.prototxt
    └── age_net.caffemodel
```

## 📸 Usage

1. **Upload Image** — Click "Upload Image" to select a photo. Detected faces will be highlighted with bounding boxes and predicted age ranges.
2. **Webcam** — Click "Start Webcam" for real-time detection. Click "Stop Webcam" to end.
3. **Save** — Click "Save Result" to export the annotated image.

## ⚠️ Notes

- Age prediction provides approximate ranges, not exact ages.
- Accuracy depends on image quality, lighting, and face visibility.
- The system uses demonstration-grade models suitable for educational purposes.
