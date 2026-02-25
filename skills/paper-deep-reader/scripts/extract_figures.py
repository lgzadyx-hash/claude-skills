#!/usr/bin/env python3
"""
Extract figures from a PDF file using PyMuPDF.

Usage:
    py extract_figures.py <pdf_path> [--output <output_dir>] [--min-size <pixels>]

Arguments:
    pdf_path        Path to the PDF file
    --output, -o    Output directory for extracted images (default: <pdf_dir>/figures)
    --min-size, -m  Minimum width/height in pixels to filter small icons (default: 80)

Output:
    Extracts all images with naming convention: page{N}_img{M}_{W}x{H}.{ext}
    Prints a summary mapping of extracted images at the end.

Dependencies:
    pip install PyMuPDF
"""

import sys
import os
import argparse

try:
    import fitz  # PyMuPDF
except ImportError:
    print("Error: PyMuPDF not installed. Run: pip install PyMuPDF", file=sys.stderr)
    sys.exit(1)


def extract_figures(pdf_path, output_dir=None, min_size=80):
    if not os.path.isfile(pdf_path):
        print(f"Error: PDF not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)

    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(pdf_path), "figures")

    os.makedirs(output_dir, exist_ok=True)

    doc = fitz.open(pdf_path)
    img_count = 0
    results = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        image_list = page.get_images(full=True)
        for img_idx, img_info in enumerate(image_list):
            xref = img_info[0]
            try:
                base_image = doc.extract_image(xref)
                if not base_image:
                    continue
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]
                width = base_image.get("width", 0)
                height = base_image.get("height", 0)
                if width < min_size or height < min_size:
                    continue
                img_count += 1
                img_filename = f"page{page_num+1}_img{img_idx+1}_{width}x{height}.{image_ext}"
                img_path = os.path.join(output_dir, img_filename)
                with open(img_path, "wb") as f:
                    f.write(image_bytes)
                results.append({
                    "page": page_num + 1,
                    "filename": img_filename,
                    "width": width,
                    "height": height,
                })
                print(f"[Page {page_num+1}] Saved: {img_filename} ({width}x{height})")
            except Exception as e:
                print(f"[Page {page_num+1}] Error extracting image: {e}", file=sys.stderr)

    doc.close()

    print(f"\nTotal images extracted: {img_count}")
    print(f"Output directory: {output_dir}")

    if results:
        print("\n--- Image Summary ---")
        for r in results:
            print(f"  Page {r['page']:>2}: {r['filename']}")

    return results


def main():
    parser = argparse.ArgumentParser(description="Extract figures from a PDF file.")
    parser.add_argument("pdf_path", help="Path to the PDF file")
    parser.add_argument("-o", "--output", default=None, help="Output directory (default: <pdf_dir>/figures)")
    parser.add_argument("-m", "--min-size", type=int, default=80, help="Minimum image dimension in pixels (default: 80)")
    args = parser.parse_args()

    extract_figures(args.pdf_path, args.output, args.min_size)


if __name__ == "__main__":
    main()
