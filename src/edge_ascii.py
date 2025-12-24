import numpy as np
from PIL import Image
import argparse
import os

BRIGHTNESS_CHARS = '@%

EDGE_HORIZONTAL = '-='
EDGE_VERTICAL = '|!'
EDGE_DIAGONAL_RIGHT = '/7'
EDGE_DIAGONAL_LEFT = '\\\\'

def compute_eigenvalues_2x2(a: float, b: float, c: float, d: float) -> tuple:

    trace = a + d
    det = a * d - b * c

    discriminant = trace * trace - 4 * det

    if discriminant < 0:
        discriminant = 0

    sqrt_disc = np.sqrt(discriminant)

    lambda1 = (trace + sqrt_disc) / 2
    lambda2 = (trace - sqrt_disc) / 2

    return max(lambda1, lambda2), min(lambda1, lambda2)

def compute_eigenvector_2x2(a: float, b: float, c: float, d: float,
                            eigenvalue: float) -> tuple:

    if abs(b) > 1e-10:
        vx = b
        vy = eigenvalue - a
    elif abs(c) > 1e-10:
        vx = eigenvalue - d
        vy = c
    elif abs(a - eigenvalue) < 1e-10:
        vx, vy = 1.0, 0.0
    else:
        vx, vy = 0.0, 1.0

    norm = np.sqrt(vx*vx + vy*vy)
    if norm > 1e-10:
        vx /= norm
        vy /= norm

    return vx, vy

def sobel_gradients(image: np.ndarray) -> tuple:

    sobel_x = np.array([[-1, 0, 1],
                        [-2, 0, 2],
                        [-1, 0, 1]], dtype=np.float64)

    sobel_y = np.array([[-1, -2, -1],
                        [ 0,  0,  0],
                        [ 1,  2,  1]], dtype=np.float64)

    padded = np.pad(image, 1, mode='edge')

    h, w = image.shape
    Gx = np.zeros_like(image, dtype=np.float64)
    Gy = np.zeros_like(image, dtype=np.float64)

    for i in range(h):
        for j in range(w):
            region = padded[i:i+3, j:j+3]
            Gx[i, j] = np.sum(region * sobel_x)
            Gy[i, j] = np.sum(region * sobel_y)

    return Gx, Gy

def compute_structure_tensor(Gx: np.ndarray, Gy: np.ndarray,
                             window_size: int = 3) -> tuple:

    Gx2 = Gx * Gx
    Gy2 = Gy * Gy
    GxGy = Gx * Gy

    half = window_size // 2
    h, w = Gx.shape

    Sxx = np.zeros_like(Gx)
    Sxy = np.zeros_like(Gx)
    Syy = np.zeros_like(Gx)

    padded_xx = np.pad(Gx2, half, mode='edge')
    padded_xy = np.pad(GxGy, half, mode='edge')
    padded_yy = np.pad(Gy2, half, mode='edge')

    for i in range(h):
        for j in range(w):
            Sxx[i, j] = np.mean(padded_xx[i:i+window_size, j:j+window_size])
            Sxy[i, j] = np.mean(padded_xy[i:i+window_size, j:j+window_size])
            Syy[i, j] = np.mean(padded_yy[i:i+window_size, j:j+window_size])

    return Sxx, Sxy, Syy

def get_edge_character(lambda1: float, lambda2: float, vx: float, vy: float,
                       brightness: float, edge_threshold: float = 500.0) -> str:

    edge_strength = lambda1 - lambda2

    b = brightness / 255.0

    edge_ratio = 0
    if lambda1 > 1e-10:
        edge_ratio = (lambda1 - lambda2) / lambda1

    if edge_strength > edge_threshold and edge_ratio > 0.5 and b < 0.85:

        angle = np.arctan2(vy, vx)
        angle_deg = np.degrees(angle) % 180

        if 0 <= angle_deg < 30 or 150 <= angle_deg <= 180:
            return '-'
        elif 30 <= angle_deg < 60:
            return '/'
        elif 60 <= angle_deg < 120:
            return '|'
        else:
            return '\\'

    chars = BRIGHTNESS_CHARS
    idx = int(b * (len(chars) - 1))
    idx = max(0, min(len(chars) - 1, idx))
    return chars[idx]

def image_to_ascii_edge_enhanced(image_path: str, width: int = 80,
                                  edge_threshold: float = 50.0) -> str:

    img = Image.open(image_path)

    aspect = img.height / img.width
    height = int(width * aspect * 0.5)

    img = img.resize((width, height), Image.Resampling.LANCZOS)
    img = img.convert('L')
    pixels = np.array(img, dtype=np.float64)

    Gx, Gy = sobel_gradients(pixels)

    Sxx, Sxy, Syy = compute_structure_tensor(Gx, Gy)

    h, w = pixels.shape
    lines = []

    for i in range(h):
        line = ''
        for j in range(w):

            a, b, d = Sxx[i, j], Sxy[i, j], Syy[i, j]

            lambda1, lambda2 = compute_eigenvalues_2x2(a, b, b, d)

            vx, vy = compute_eigenvector_2x2(a, b, b, d, lambda1)

            char = get_edge_character(lambda1, lambda2, vx, vy,
                                      pixels[i, j], edge_threshold)
            line += char

        lines.append(line)

    return '\n'.join(lines)

def image_to_ascii_color_tensor(image_path: str, width: int = 80,
                                edge_threshold: float = 50.0) -> str:

    img = Image.open(image_path)

    aspect = img.height / img.width
    height = int(width * aspect * 0.5)
    img = img.resize((width, height), Image.Resampling.LANCZOS)

    img_rgb = img.convert('RGB')
    r, g, b = img_rgb.split()

    Gx_r, Gy_r = sobel_gradients(np.array(r, dtype=np.float64))
    Gx_g, Gy_g = sobel_gradients(np.array(g, dtype=np.float64))
    Gx_b, Gy_b = sobel_gradients(np.array(b, dtype=np.float64))

    Sxx_r, Sxy_r, Syy_r = compute_structure_tensor(Gx_r, Gy_r)
    Sxx_g, Sxy_g, Syy_g = compute_structure_tensor(Gx_g, Gy_g)
    Sxx_b, Sxy_b, Syy_b = compute_structure_tensor(Gx_b, Gy_b)

    Sxx = Sxx_r + Sxx_g + Sxx_b
    Sxy = Sxy_r + Sxy_g + Sxy_b
    Syy = Syy_r + Syy_g + Syy_b

    img_gray = img.convert('L')
    pixels_lum = np.array(img_gray, dtype=np.float64)

    h, w = pixels_lum.shape
    lines = []

    for i in range(h):
        line = ''
        for j in range(w):
            a, b_val, d = Sxx[i, j], Sxy[i, j], Syy[i, j]

            lambda1, lambda2 = compute_eigenvalues_2x2(a, b_val, b_val, d)
            vx, vy = compute_eigenvector_2x2(a, b_val, b_val, d, lambda1)

            char = get_edge_character(lambda1, lambda2, vx, vy,
                                      pixels_lum[i, j], edge_threshold)
            line += char
        lines.append(line)

    return '\n'.join(lines)

def image_to_ascii_simple(image_path: str, width: int = 80) -> str:

    img = Image.open(image_path)
    aspect = img.height / img.width
    height = int(width * aspect * 0.5)

    img = img.resize((width, height), Image.Resampling.LANCZOS)
    img = img.convert('L')
    pixels = np.array(img)

    chars = BRIGHTNESS_CHARS
    num_chars = len(chars)

    lines = []
    for row in pixels:
        line = ''
        for pixel in row:
            idx = int((pixel / 255) * (num_chars - 1))
            idx = max(0, min(num_chars - 1, idx))
            line += chars[idx]
        lines.append(line)

    return '\n'.join(lines)

def compare_methods(image_path: str, width: int = 40,
                    output_prefix: str = 'comparison') -> None:

    print(f"\nComparing methods at width={width}")
    print("=" * 60)

    simple = image_to_ascii_simple(image_path, width)
    enhanced = image_to_ascii_edge_enhanced(image_path, width)

    with open(f'{output_prefix}_simple_w{width}.txt', 'w') as f:
        f.write(f"Simple Brightness Method (width={width})\n")
        f.write("=" * width + "\n")
        f.write(simple)

    with open(f'{output_prefix}_edge_w{width}.txt', 'w') as f:
        f.write(f"Edge-Enhanced Method (width={width})\n")
        f.write("=" * width + "\n")
        f.write(enhanced)

    try:
        color = image_to_ascii_color_tensor(image_path, width)
        with open(f'{output_prefix}_colortensor_w{width}.txt', 'w') as f:
            f.write(f"Color Tensor Method (width={width})\n")
            f.write("=" * width + "\n")
            f.write(color)
        print(f"Saved: {output_prefix}_colortensor_w{width}.txt")
    except Exception as e:
        print(f"Skipped color tensor: {e}")

    print(f"\nSIMPLE (brightness only):")
    print("-" * width)
    print(simple)

    print(f"\nEDGE-ENHANCED (eigenvalue analysis):")
    print("-" * width)
    print(enhanced)

    print(f"\nSaved: {output_prefix}_simple_w{width}.txt")
    print(f"Saved: {output_prefix}_edge_w{width}.txt")

def main():
    parser = argparse.ArgumentParser(
        description='Edge-Enhanced ASCII Art using Eigenvalue Analysis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=
    )

    parser.add_argument('image', help='Path to input image')
    parser.add_argument('--width', '-w', type=int, default=60,
                        help='Output width in characters (default: 60)')
    parser.add_argument('--threshold', '-t', type=float, default=50.0,
                        help='Edge detection threshold (default: 50)')
    parser.add_argument('--compare', '-c', action='store_true',
                        help='Compare with simple brightness method')
    parser.add_argument('--output', '-o', type=str, default='output',
                        help='Output prefix for comparison files')
    parser.add_argument('--method', '-m', choices=['edge', 'simple', 'color'],
                        default='edge', help='Method to use')
    parser.add_argument('--color', action='store_true', help='Use Color Structure Tensor')

    args = parser.parse_args()

    if not os.path.exists(args.image):
        print(f"Error: File not found: {args.image}")
        return

    if args.compare:

        for w in [20, 40, 60]:
            compare_methods(args.image, w, args.output)
    else:
        if args.method == 'edge':
            result = image_to_ascii_edge_enhanced(args.image, args.width,
                                                   args.threshold)
        elif args.method == 'color' or args.color:
            result = image_to_ascii_color_tensor(args.image, args.width,
                                                 args.threshold)
        else:
            result = image_to_ascii_simple(args.image, args.width)

        print(result)

if __name__ == "__main__":
    main()
