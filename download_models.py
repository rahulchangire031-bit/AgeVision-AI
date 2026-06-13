"""
Download pre-trained models for face detection and age prediction.
Run this script once before using the Age Detection System.
"""

import os
import urllib.request
import sys

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")

MODELS = {
    # Face detection model (Caffe SSD)
    "deploy.prototxt": "https://raw.githubusercontent.com/opencv/opencv/3.4.0/samples/dnn/face_detector/deploy.prototxt",
    "res10_300x300_ssd_iter_140000.caffemodel": "https://raw.githubusercontent.com/opencv/opencv_3rdparty/dnn_samples_face_detector_20170830/res10_300x300_ssd_iter_140000.caffemodel",
    # Age prediction model
    "age_deploy.prototxt": "https://raw.githubusercontent.com/spmallick/learnopencv/master/AgeGender/age_deploy.prototxt",
    "age_net.caffemodel": "https://raw.githubusercontent.com/eveningglow/age-and-gender-classification/5b60d9f8a8608cdbbcdaaa39bf28f351e8d8553b/model/age_net.caffemodel",
}


def download_file(url: str, dest: str) -> None:
    """Download a file from *url* to *dest* with a simple progress indicator."""
    if os.path.exists(dest):
        print(f"  [SKIP] {os.path.basename(dest)} already exists.")
        return

    print(f"  Downloading {os.path.basename(dest)} ...")

    def _progress(block_num, block_size, total_size):
        downloaded = block_num * block_size
        if total_size > 0:
            pct = min(100, downloaded * 100 // total_size)
            bar = "#" * (pct // 2) + "-" * (50 - pct // 2)
            sys.stdout.write(f"\r  [{bar}] {pct}%")
            sys.stdout.flush()

    urllib.request.urlretrieve(url, dest, reporthook=_progress)
    print(f"\n  [OK] Saved to {dest}")


def main():
    os.makedirs(MODEL_DIR, exist_ok=True)
    print("=" * 60)
    print("  Age Detection System — Model Downloader")
    print("=" * 60)
    for filename, url in MODELS.items():
        dest = os.path.join(MODEL_DIR, filename)
        try:
            download_file(url, dest)
        except Exception as exc:
            print(f"\n  [FAIL] Failed to download {filename}: {exc}")
            sys.exit(1)
    print("\n" + "=" * 60)
    print("  All models downloaded successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
