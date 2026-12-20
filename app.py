from pathlib import Path
import io

import cv2
import easyocr
import numpy as np
import streamlit as st
from PIL import Image, ImageOps

st.set_page_config(
    page_title="MediKiosk OCR",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-title {font-size: 2.35rem; font-weight: 750; letter-spacing: -1px;}
    .sub-title {color: #64748b; margin-top: -12px;}
    .notice {padding: 0.9rem 1rem; border-radius: 0.7rem; background: #fff7ed;
               border: 1px solid #fed7aa; color: #7c2d12;}
    .small-note {color: #64748b; font-size: 0.88rem;}
</style>
<div class="main-title">🩺 MediKiosk OCR</div>
<div class="sub-title">Medical document text extraction · Printed + handwritten English</div>
""", unsafe_allow_html=True)

st.write("Upload a clear photo or scan of a prescription or medical document. MediKiosk OCR will try to extract the visible text.")
st.markdown(
    '<div class="notice"><b>Safety notice:</b> This is a text-extraction demo, not a medical decision tool. '
    'OCR can misread handwriting, medicine names, numbers, and dosages. Always compare the result with the original document '
    'and ask a qualified healthcare professional to verify it before acting on it.</div>',
    unsafe_allow_html=True,
)

@st.cache_resource(show_spinner="Loading the OCR engine for the first time…")
def load_reader():
    # CPU mode is more compatible with hosted environments such as Streamlit Community Cloud.
    return easyocr.Reader(["en"], gpu=False, verbose=False)


def prepare_image(image: Image.Image, mode: str) -> np.ndarray:
    image = ImageOps.exif_transpose(image).convert("RGB")
    rgb = np.array(image)
    if mode == "Original":
        return rgb

    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    # Improve local contrast while retaining a grayscale image for OCR.
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    return cv2.cvtColor(enhanced, cv2.COLOR_GRAY2RGB)


def run_ocr(reader, image_array: np.ndarray):
    results = reader.readtext(
        image_array,
        detail=1,
        paragraph=False,
        decoder="greedy",
        batch_size=1,
    )
    lines = []
    for item in results:
        if len(item) >= 3:
            text = str(item[1]).strip()
            confidence = float(item[2])
            if text:
                lines.append({"text": text, "confidence": confidence})
    return lines

with st.sidebar:
    st.header("Settings")
    image_mode = st.radio(
        "Image preparation",
        ["Enhanced", "Original"],
        index=0,
        help="Enhanced mode improves contrast for many scans. If the result looks worse, try Original.",
    )
    st.caption("OCR language: English")
    st.divider()
    st.caption("Privacy: this demo does not save uploaded images to a database. Avoid uploading documents unless you are comfortable processing them in this app's hosting environment.")

uploaded_file = st.file_uploader(
    "Choose a prescription or medical document image",
    type=["png", "jpg", "jpeg", "webp", "bmp", "tif", "tiff"],
    help="Use a well-lit, straight, high-resolution image. Supported formats: PNG, JPG, JPEG, WEBP, BMP, TIFF.",
)

if uploaded_file is not None:
    try:
        image = Image.open(io.BytesIO(uploaded_file.getvalue()))
        image = ImageOps.exif_transpose(image).convert("RGB")
        left, right = st.columns([1, 1], gap="large")
        with left:
            st.subheader("Uploaded document")
            st.image(image, use_container_width=True)
            st.caption(f"{image.width} × {image.height} pixels")

        with right:
            st.subheader("Extract text")
            if st.button("🔎 Run OCR", type="primary", use_container_width=True):
                try:
                    reader = load_reader()
                    prepared = prepare_image(image, image_mode)
                    with st.spinner("Reading the document…"):
                        lines = run_ocr(reader, prepared)
                    st.session_state["ocr_lines"] = lines
                    st.session_state["ocr_filename"] = uploaded_file.name
                except Exception as exc:
                    st.error("The OCR engine could not process this image.")
                    st.exception(exc)

            if "ocr_lines" in st.session_state:
                lines = st.session_state["ocr_lines"]
                if lines:
                    full_text = "\n".join(line["text"] for line in lines)
                    average_confidence = sum(line["confidence"] for line in lines) / len(lines)
                    m1, m2 = st.columns(2)
                    m1.metric("Text lines found", len(lines))
                    m2.metric("Average OCR confidence", f"{average_confidence:.0%}")
                    st.caption("Confidence is the OCR engine's estimate, not a guarantee that the text is correct.")
                    edited_text = st.text_area(
                        "Review and edit extracted text",
                        value=full_text,
                        height=300,
                        key="editable_ocr_text",
                        help="Correct spelling, medicine names, strengths, and numbers against the original document.",
                    )
                    download_name = Path(st.session_state.get("ocr_filename", "prescription")).stem
                    st.download_button(
                        "⬇️ Download extracted text",
                        data=edited_text.encode("utf-8"),
                        file_name=f"{download_name}_ocr.txt",
                        mime="text/plain",
                        use_container_width=True,
                    )
                    with st.expander("View OCR confidence for each line"):
                        for index, line in enumerate(lines, start=1):
                            st.write(f"**{index}.** {line['text']}  ·  {line['confidence']:.0%}")
                else:
                    st.warning("No text was detected. Try a sharper image, better lighting, or switch the Image preparation setting.")
    except Exception as exc:
        st.error("This image could not be opened. Please upload a valid image file.")
        st.exception(exc)
else:
    st.info("👆 Upload an image to get started.")
    st.markdown("**Tips for better results**")
    st.markdown("- Place the paper on a flat surface and photograph it from directly above.\n- Use bright, even lighting and avoid shadows.\n- Keep the entire prescription in frame.\n- For handwriting, use a high-resolution, sharply focused image.\n- Review every extracted word and number manually.")

st.divider()
st.markdown('<p class="small-note">MediKiosk OCR · Educational prototype · Not for diagnosis, prescribing, or medication administration.</p>', unsafe_allow_html=True)
