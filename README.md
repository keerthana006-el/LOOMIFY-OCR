# MediKiosk OCR 🩺

A beginner-friendly Streamlit application that extracts English text from **printed and handwritten prescription images** using EasyOCR.

> **Medical safety:** This is an educational OCR prototype only. It does not verify prescriptions, identify medicines safely, interpret dosage instructions, diagnose conditions, or recommend treatment. OCR can confuse similar-looking letters and numbers. A qualified healthcare professional must verify all extracted information against the original document before it is used.

## Features

- Upload prescription/document images: PNG, JPG, JPEG, WEBP, BMP, and TIFF.
- OCR for printed text and an attempt at handwritten English text.
- Original or contrast-enhanced image preparation.
- Editable extracted text.
- Per-line and average OCR confidence estimates.
- Download reviewed text as a `.txt` file.
- No application database or permanent image-storage feature.

## Project structure

```text
MediKiosk-OCR/
├── .streamlit/
│   └── config.toml
├── .gitignore
├── README.md
├── app.py
├── requirements.txt
└── runtime.txt
```

## Run locally

Python 3.11 is recommended.

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/MediKiosk-OCR.git
cd MediKiosk-OCR
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

EasyOCR downloads its English recognition model the first time it runs. The first launch therefore needs an internet connection and may take a little longer.

### 4. Start the app

```bash
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

## Push to GitHub

Create an empty repository on GitHub named `MediKiosk-OCR` (do not add a README there if you already have this one). From the project folder, run:

```bash
git init
git add .
git commit -m "Build MediKiosk OCR app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/MediKiosk-OCR.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. If `origin` already exists, use `git remote set-url origin https://github.com/YOUR-USERNAME/MediKiosk-OCR.git` instead of `git remote add origin ...`.

## Deploy with Streamlit Community Cloud

1. Push this project to GitHub.
2. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/) using GitHub.
3. Select **Create app** and choose your `MediKiosk-OCR` repository.
4. Set the branch to `main` and the main file path to `app.py`.
5. Choose Python 3.11 if the deployment settings offer a Python version selector.
6. Select **Deploy** and wait for dependencies and the EasyOCR model to install.

The first deployment can take several minutes because EasyOCR and its model files are comparatively large. If the build runs out of memory or fails while installing PyTorch, use a hosting environment with more RAM; this lightweight demo cannot guarantee that every free hosting tier will have sufficient resources.

## How it works

1. Streamlit accepts an image upload.
2. OpenCV optionally improves image contrast.
3. EasyOCR detects text regions and recognizes English characters.
4. The app displays recognized lines and confidence estimates.
5. The user edits the text and downloads the reviewed result.

## Limitations

- Handwriting recognition is best-effort and may perform poorly on cursive, faint, overlapping, or low-resolution writing.
- This version recognizes English only. It does not support multilingual prescriptions or reliably parse medicine/dosage fields into structured medical data.
- It accepts image files, not PDF files.
- OCR confidence is not clinical confidence or proof of correctness.
- Do not use the output to make medication or treatment decisions.

## License

For learning and demonstration. Add a license file if you intend to distribute or modify the project publicly.
