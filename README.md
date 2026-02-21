# Smart Desktop Media Organizer

[![GitHub Repo](https://img.shields.io/badge/repo-desktop--media--ai--organizer-blue?style=flat-square)](https://github.com/MAhsaanUllah/desktop-media-ai-organizer)
[![License](https://img.shields.io/badge/license-Educational-lightgrey?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11-blue?style=flat-square)](https://www.python.org/downloads/release/python-3110/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.32.2-brightgreen?style=flat-square)](https://streamlit.io/)

> An AI-powered solution for automatically organizing your desktop media files (images, screenshots, memes, documents, etc.) using deep learning.

---

## App Preview

Below is the latest preview of the Streamlit web application interface:

![App Preview](app_preview.png)

---

## Features

- **Streamlit Web App:** Easy-to-use graphical interface (`app_streamlit.py`)
- **Command-Line Interface:** Automation via terminal (`app.py`)
- **AI-Based Image Classification:** Powered by MobileNetV2 (`classifier.py`, `model/mobilenetv2.h5`)
- **Customizable Settings:** Flexible configuration (`config.py`)
- **Dataset Builder:** Download images for training (`download_images.py`)
- **Smart Organizer:** Categorize files automatically (`organizer.py`)
- **Model Retraining:** Simple retraining workflow (`train_model.py`)

---

## Project Structure

```text
SMART_DESKTOP_MEDIA_ORGANIZER/
│   app_streamlit.py        # Streamlit web app
│   app.py                 # CLI version
│   classifier.py          # Image classification logic
│   config.py              # Project configuration
│   download_images.py     # Download images for dataset
│   organizer.py           # Organize files logic
│   train_model.py         # Train/retrain AI model
│   requirements.txt       # Python dependencies
│   README.md              # Project documentation
│   SETUP_GUIDE.md         # Step-by-step setup guide
│
├── dataset/
│   ├── train/             # Training images (by category)
│   └── val/               # Validation images (by category)
│
├── model/
│   └── mobilenetv2.h5     # Trained AI model weights
│
└── .venv/                 # Python virtual environment (not included in repo)
```

---

## Python Version & Virtual Environment

This project is recommended to run with **Python 3.11**.

It is highly recommended to use a virtual environment (`.venv`) to manage dependencies and avoid conflicts with system packages. The `.venv` folder contains all installed libraries and Python binaries specific to this project.

### Creating & Activating `.venv`

```powershell
python -m venv .venv
.venv\Scripts\activate  # On Windows
```

---

### Example requirements.txt (Compatible Libraries)

Below are commonly used libraries for this project with example versions compatible with Python 3.11. Adjust versions as needed to match your actual requirements:

```text
streamlit==1.32.2
tensorflow==2.15.0
keras==2.15.0
numpy==1.26.4
pandas==2.2.1
scikit-learn==1.4.1.post1
opencv-python==4.9.0.80
Pillow==10.2.0
matplotlib==3.8.3
requests==2.31.0
```

You can add or remove libraries as per your project needs. These versions are compatible with Python 3.11 and should not cause conflicts.

---

## Setup & Installation

1. **Clone** this repository and navigate to the project folder.
2. **Create & activate** a virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate  # On Windows
   ```
3. **Install dependencies:**
   ```powershell
   cd SMART_DESKTOP_MEDIA_ORGANIZER
   pip install -r requirements.txt
   ```
4. *(Optional)* Prepare your dataset in the `dataset/` folder.

---

## Running the App

- **Streamlit Web App:**
  ```powershell
  streamlit run app_streamlit.py
  ```
- **Command Line:**
  ```powershell
  python app.py
  ```

---

## Training the Model

To retrain the AI model with your own data:

```powershell
python train_model.py
```

---

## File Descriptions

- **app_streamlit.py**: Streamlit web interface for organizing files.
- **app.py**: Command-line interface for organizing files.
- **classifier.py**: Contains the image classification logic and model loading.
- **config.py**: Stores configuration variables and settings.
- **download_images.py**: Script to download images for dataset creation.
- **organizer.py**: Main logic for organizing files into categories.
- **train_model.py**: Script to train or retrain the AI model.
- **requirements.txt**: List of required Python packages.
- **model/mobilenetv2.h5**: Pre-trained MobileNetV2 model weights.
- **dataset/**: Contains training and validation images, organized by category.
- **.venv/**: Virtual environment folder (not included in version control).

---

## Authors

- Muhammad Ahsaan Ullah 
- Rana Muhammad Irtaza Zaman 
- Computer Vision Project

---

## License

This project is for educational purposes.

> **Note:** The `dataset/` folder is necessary to upload for proper operation of the project. Ensure your dataset is included when sharing or deploying this repository.
