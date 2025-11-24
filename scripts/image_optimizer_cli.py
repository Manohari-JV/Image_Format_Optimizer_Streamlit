import os
import time
import argparse
import numpy as np
import pandas as pd
from PIL import Image
import pillow_avif  # Enables AVIF support for Pillow
from skimage.metrics import structural_similarity as ssim, peak_signal_noise_ratio as psnr
from codecarbon import EmissionsTracker

# ----------------------------- CLI ARGUMENTS -----------------------------
parser = argparse.ArgumentParser(description="🌱 Green Computing: Image Format Optimizer (CLI Version)")
parser.add_argument("--input", default="input_images", help="Input folder containing .jpg/.jpeg/.png images")
parser.add_argument("--output", default="output_images", help="Folder to store optimized images")
parser.add_argument("--formats", nargs="+", default=["JPEG", "WEBP", "AVIF"], help="Output formats to compare")
parser.add_argument("--quality", type=int, default=85, help="Quality percentage (10–100)")
args = parser.parse_args()

os.makedirs(args.output, exist_ok=True)

print("🌿 Green Computing: Image Format Optimizer (CLI)")
print("-------------------------------------------------")
print(f"📂 Input Directory : {args.input}")
print(f"💾 Output Directory: {args.output}")
print(f"🎨 Formats Selected : {', '.join(args.formats)}")
print(f"⚙️  Quality Level   : {args.quality}%\n")

# ----------------------------- HELPER FUNCTIONS -----------------------------
def measure(fn, *a, **kw):
    """Measure execution time and estimated CO₂ emissions."""
    tracker = EmissionsTracker(save_to_file=False, measure_power_secs=1)
    tracker.start()
    start = time.perf_counter()
    result = fn(*a, **kw)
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

# ----------------------------- MAIN PROCESS -----------------------------
rows = []
images = [f for f in os.listdir(args.input) if f.lower().endswith((".jpg", ".jpeg", ".png"))]

if not images:
    print("⚠️  No images found in the input folder. Please add JPG/JPEG/PNG files and rerun.")
    exit()

total = len(images) * len(args.formats)
done = 0

print(f"🔍 Found {len(images)} image(s). Starting optimization...\n")

for img_name in images:
    img_path = os.path.join(args.input, img_name)
    original = Image.open(img_path)

    for fmt in args.formats:
        out_ext = fmt.lower()
        out_name = f"{os.path.splitext(img_name)[0]}_{out_ext}.{out_ext}"
        out_path = os.path.join(args.output, out_name)

        try:
            # Save & measure
            _, time_s, co2 = measure(original.save, out_path, format=fmt, quality=args.quality)
            comp = Image.open(out_path)
            size_kb = os.path.getsize(out_path) / 1024.0
            ssim_score, psnr_score = image_quality(original, comp)

            rows.append({
                "Image": img_name,
                "Format": fmt,
                "Quality": args.quality,
                "Size_KB": round(size_kb, 2),
                "Time_s": round(time_s, 4),
                "Energy_kgCO2": round(co2, 6),
                "SSIM": round(ssim_score, 4),
                "PSNR": round(psnr_score, 2),
            })

            done += 1
            print(f"✅ {img_name} → {fmt:<5} | Size: {size_kb:8.2f} KB | SSIM: {ssim_score:.4f} | PSNR: {psnr_score:.2f} | Time: {time_s:.3f}s | CO₂: {co2:.6f}")

        except Exception as e:
            print(f"❌ Error processing {img_name} ({fmt}): {e}")

print("\n📊 All conversions complete! Generating report...")

# ----------------------------- SAVE RESULTS -----------------------------
df = pd.DataFrame(rows)
csv_path = os.path.join(args.output, "results.csv")
df.to_csv(csv_path, index=False)

# Display summary
summary = df.groupby("Format")[["Size_KB", "SSIM", "Time_s", "Energy_kgCO2"]].mean().round(3)
print("\n📈 Average Results per Format:")
print(summary.to_string())

print(f"\n💾 Detailed results saved to: {csv_path}")
print("🌱 Optimization completed successfully!")
