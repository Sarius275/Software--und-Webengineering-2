#!/usr/bin/env python3
"""
PNG Icon Resizer for PWA

Takes a high-resolution PNG image and creates all the sizes needed for a PWA.
The script accepts a path to the source PNG file as a command-line argument.

Usage:
    python resize_png_icons.py <path_to_png>

Example:
    python resize_png_icons.py app/static/icons/favicon-moviematcher.png
"""

import os
import sys

try:
    from PIL import Image
except ImportError:
    print("Installing Pillow library...")
    os.system("pip install Pillow")
    from PIL import Image

ICON_SIZES = [72, 96, 128, 144, 152, 192, 384, 512]


def resize_icon(source_path, output_dir):
    """
    Resize a high-resolution PNG to all PWA icon sizes.

    Args:
        source_path (str): Path to the source PNG file
        output_dir (str): Directory to save the resized icons

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        os.makedirs(output_dir, exist_ok=True)

        with Image.open(source_path) as img:
            width, height = img.size
            min_dimension = min(width, height)
            if min_dimension < 512:
                print(
                    f"Warning: Source image is small ({width}x{height}). Icons may be blurry."
                )

            for size in ICON_SIZES:
                output_path = os.path.join(output_dir, f"icon-{size}x{size}.png")
                resized_img = img.resize((size, size), Image.LANCZOS)
                resized_img.save(output_path, "PNG", optimize=True)
                print(f"Generated: {output_path}")

            splash_size = int(ICON_SIZES[-1] * 1.5)
            splash_path = os.path.join(output_dir, "splash.png")
            splash_img = img.resize((splash_size, splash_size), Image.LANCZOS)
            splash_img.save(splash_path, "PNG", optimize=True)
            print(f"Generated: {splash_path}")

            print(f"Successfully generated all PWA icons in {output_dir}")
            return True

    except Exception as exception:
        print(f"Error: {exception}")
        return False


def main():
    """Process command line arguments and resize the icon."""
    if len(sys.argv) > 1:
        source_path = sys.argv[1]
    else:
        source_path = "app/static/icons/favicon-moviematcher.png"
        print(f"No source path provided, using default: {source_path}")

    if not os.path.exists(source_path):
        print(f"Error: Source file not found: {source_path}")
        print("Usage: python resize_png_icons.py <path_to_png>")
        sys.exit(1)

    output_dir = os.path.dirname(source_path)

    print(f"Resizing {source_path} to PWA icon sizes...")
    success = resize_icon(source_path, output_dir)

    if success:
        print("\nPWA icon generation complete! The following icons are now available:")
        for size in ICON_SIZES:
            print(f"- icon-{size}x{size}.png")
        print("- splash.png")
    else:
        print("\nIcon generation failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()
