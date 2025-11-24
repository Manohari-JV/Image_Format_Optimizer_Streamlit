
# 🌱 Image Format Optimizer — Green Computing Demo

Compare JPEG, WebP, and AVIF for size, quality (SSIM/PSNR), time, and estimated energy using a simple Streamlit app.

## Quick Start (Windows 11 / Python 3.10+)

```bash
pip install -r requirements.txt
streamlit run app.py
```

- Upload your images or use the **3 sample images** already in `input_images/`.
- Pick formats and quality, click **Run Optimization**, and view charts & download the CSV.

## CLI (optional)
```bash
python scripts/image_optimizer_cli.py --quality 85
```

## Notes
- **Energy** values come from **CodeCarbon** estimates on CPU and are intended for **comparisons**, not absolute carbon accounting.
- AVIF/WebP encoders in Pillow are CPU-only here; encoding time can be higher but transfer size is typically much smaller.
