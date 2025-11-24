import streamlit as st
import os, time
import numpy as np
import pandas as pd
from PIL import Image
import pillow_avif  # Enables AVIF support for Pillow
from skimage.metrics import structural_similarity as ssim, peak_signal_noise_ratio as psnr
from codecarbon import EmissionsTracker

# ------------------------ Streamlit UI Setup ------------------------
st.set_page_config(page_title="Image Format Optimizer", page_icon="🌱")
st.title("🌱 Green Computing: Image Format Optimizer")
st.write("Compare **JPEG**, **WebP**, and **AVIF** formats in terms of file size, quality, time, and estimated energy use.")

# ------------------------ Directory Setup ------------------------
input_dir = "input_images"
output_dir = "output_images"
os.makedirs(input_dir, exist_ok=True)
os.makedirs(output_dir, exist_ok=True)

# ------------------------ User Controls ------------------------
formats = st.multiselect("Choose formats to compare", ["JPEG", "WEBP", "AVIF"], default=["JPEG", "WEBP", "AVIF"])
quality = st.slider("Select Quality (%)", 10, 100, 85)
st.caption("💡 Tip: WebP and AVIF can achieve similar visual quality at lower quality% than JPEG.")

uploaded_files = st.file_uploader("Upload Images (JPG, JPEG, PNG)", type=["jpg", "jpeg", "png"], accept_multiple_files=True)

if uploaded_files:
    for file in uploaded_files:
        path = os.path.join(input_dir, file.name)
        with open(path, "wb") as f:
            f.write(file.read())
    st.success(f"✅ Uploaded {len(uploaded_files)} image(s) successfully!")

# List available input images
examples = [f for f in os.listdir(input_dir) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
if examples:
    st.write("📂 **Available Images:**", ", ".join(examples))
else:
    st.info("No input images found. Please upload JPG or PNG images above to continue.")

# ------------------------ Helper Functions ------------------------
def measure(fn, *args, **kwargs):
    """Measure time and CO2 emissions for a function call."""
    tracker = EmissionsTracker(save_to_file=False, measure_power_secs=1)
    tracker.start()
    start = time.perf_counter()
    result = fn(*args, **kwargs)
    end = time.perf_counter()
    emissions = tracker.stop() or 0.0
    return result, end - start, emissions

def image_quality(original, compressed):
    """Compute SSIM and PSNR between two images."""
    orig = np.array(original.convert("RGB"))
    comp = np.array(compressed.convert("RGB"))
    ssim_score = ssim(orig, comp, channel_axis=2, data_range=255)
    psnr_score = psnr(orig, comp, data_range=255)
    return float(ssim_score), float(psnr_score)

# ------------------------ Main Processing ------------------------
if st.button("🚀 Run Optimization"):
    images = [f for f in os.listdir(input_dir) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
    if not images:
        st.warning("⚠️ Please upload at least one image first.")
    else:
        rows = []
        prog = st.progress(0)
        total = len(images) * len(formats)
        done = 0

        for img_name in images:
            img_path = os.path.join(input_dir, img_name)
            original = Image.open(img_path)

            for fmt in formats:
                out_ext = fmt.lower()
                out_name = f"{os.path.splitext(img_name)[0]}_{out_ext}.{out_ext}"
                out_path = os.path.join(output_dir, out_name)

                try:
                    # Convert & measure
                    _, time_s, co2 = measure(original.save, out_path, format=fmt, quality=quality)
                    comp = Image.open(out_path)
                    size_kb = os.path.getsize(out_path) / 1024.0
                    ssim_score, psnr_score = image_quality(original, comp)

                    rows.append({
                        "Image": img_name,
                        "Format": fmt,
                        "Quality": quality,
                        "Size_KB": round(size_kb, 2),
                        "Time_s": round(time_s, 4),
                        "Energy_kgCO2": round(co2, 6),
                        "SSIM": round(ssim_score, 4),
                        "PSNR": round(psnr_score, 2),
                    })
                except Exception as e:
                    st.error(f"Error processing {img_name} → {fmt}: {e}")

                done += 1
                prog.progress(min(1.0, done / total))

        # Display results
        if rows:
            df = pd.DataFrame(rows)
            st.success("✅ Optimization Completed Successfully!")
            st.dataframe(df, use_container_width=True)

            # Charts
            st.subheader("📊 Average File Size (KB)")
            st.bar_chart(df.groupby("Format")["Size_KB"].mean())

            st.subheader("📊 Average SSIM")
            st.bar_chart(df.groupby("Format")["SSIM"].mean())

            st.subheader("📊 Average Time (s)")
            st.bar_chart(df.groupby("Format")["Time_s"].mean())

            st.subheader("📊 Average CO₂ Emissions (kg CO₂e)")
            st.bar_chart(df.groupby("Format")["Energy_kgCO2"].mean())

            # Download results
            st.download_button(
                "📥 Download Results as CSV",
                df.to_csv(index=False).encode(),
                "optimization_results.csv",
                "text/csv"
            )

            st.info("⚡ Emission estimates are CPU-only approximations from CodeCarbon — may vary by system and grid.")
