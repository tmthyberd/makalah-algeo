"""
Simple ASCII Art Generator
===========================

A clean, simple ASCII art generator that converts images to ASCII text
using brightness-to-character mapping.

Usage:
    python simple_ascii.py image.jpg --width 80
    python simple_ascii.py photo.png --width 100 --save output.txt

Author: Timothy Bernard Soeharto
"""

import numpy as np
from PIL import Image
import argparse
import os


# Character sets ordered from darkest to lightest
CHARS_STANDARD = '@%#*+=-:. '
CHARS_DETAILED = '$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,"^`\'. '
CHARS_SIMPLE = '@#%*+=-:. '


def load_image(path: str) -> Image.Image:
    """Load an image file."""
    return Image.open(path)


def resize_image(image: Image.Image, new_width: int) -> Image.Image:
    """
    Resize image to fit the target width while maintaining aspect ratio.
    Characters are typically ~2x taller than wide, so we adjust height.
    """
    width, height = image.size
    aspect_ratio = height / width
    # Adjust for character aspect ratio (chars are taller than wide)
    new_height = int(new_width * aspect_ratio * 0.5)
    return image.resize((new_width, new_height))


def to_grayscale(image: Image.Image) -> Image.Image:
    """Convert image to grayscale."""
    return image.convert('L')


def pixels_to_ascii(image: Image.Image, chars: str = CHARS_STANDARD) -> str:
    """
    Convert grayscale image pixels to ASCII characters.
    
    Each pixel value (0-255) is mapped to a character from the charset.
    Darker pixels → denser characters, lighter pixels → sparser characters.
    """
    pixels = np.array(image)
    
    # Normalize to character index range
    # pixels go 0 (black) to 255 (white)
    # chars go from dense (dark) to sparse (light)
    num_chars = len(chars)
    
    # Map: 0 (black) → first char (dense), 255 (white) → last char (sparse)
    indices = (pixels / 255 * (num_chars - 1)).astype(int)
    indices = np.clip(indices, 0, num_chars - 1)
    
    # Build ASCII string
    lines = []
    for row in indices:
        line = ''.join(chars[idx] for idx in row)
        lines.append(line)
    
    return '\n'.join(lines)


def image_to_ascii(image_path: str, width: int = 80, 
                   chars: str = CHARS_STANDARD) -> str:
    """
    Convert an image file to ASCII art.
    
    Parameters:
        image_path: Path to image file
        width: Output width in characters
        chars: Character set to use (dark to light)
        
    Returns:
        ASCII art string
    """
    # Load and process
    image = load_image(image_path)
    image = resize_image(image, width)
    image = to_grayscale(image)
    
    # Convert to ASCII
    ascii_art = pixels_to_ascii(image, chars)
    
    return ascii_art


def main():
    parser = argparse.ArgumentParser(
        description='Simple ASCII Art Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python simple_ascii.py image.jpg
  python simple_ascii.py photo.png --width 100
  python simple_ascii.py picture.jpg --width 120 --save output.txt
  python simple_ascii.py image.png --chars detailed
        '''
    )
    
    parser.add_argument('image', help='Path to image file')
    parser.add_argument('--width', '-w', type=int, default=80,
                        help='Output width in characters (default: 80)')
    parser.add_argument('--save', '-s', type=str, default=None,
                        help='Save output to file')
    parser.add_argument('--chars', '-c', choices=['standard', 'detailed', 'simple'],
                        default='standard', help='Character set (default: standard)')
    
    args = parser.parse_args()
    
    # Check file exists
    if not os.path.exists(args.image):
        print(f"Error: File not found: {args.image}")
        return
    
    # Select character set
    char_sets = {
        'standard': CHARS_STANDARD,
        'detailed': CHARS_DETAILED,
        'simple': CHARS_SIMPLE
    }
    chars = char_sets[args.chars]
    
    # Generate ASCII art
    ascii_art = image_to_ascii(args.image, args.width, chars)
    
    # Output
    print(ascii_art)
    
    # Save if requested
    if args.save:
        with open(args.save, 'w', encoding='utf-8') as f:
            f.write(ascii_art)
        print(f"\nSaved to: {args.save}")


if __name__ == "__main__":
    main()
