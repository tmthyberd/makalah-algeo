# Color-Aware ASCII Art Generator

An advanced ASCII art generator that utilizes the **Color Structure Tensor** and eigenvalue analysis to detect "chromatic edges" in images, specifically designed to handle **isoluminant** regions where colors differ but luminance is identical.

## Overview

Traditional ASCII art generators rely on mapping pixel brightness to character density. This project improves structural representation by:
1.  **Multi-Channel Analysis**: Computing gradients for each $R, G, B$ channel separately ($S_{total} = S_R + S_G + S_B$).
2.  **Eigenvalue Analysis**: Determining edge strength and orientation from the resulting structure tensor.
3.  **Geometric Mapping**: Selecting directional characters (`/`, `\`, `|`, `-`) that align with the local color gradient.

## Project Structure

```text
makalah-algeo/
├── src/
│   ├── edge_ascii.py      # Core implementation (Color Structure Tensor)
│   └── simple_ascii.py    # Baseline brightness-mapping script
├── doc/
│   ├── makalah-edge-ascii.tex   # IEEE-style research paper
│   ├── makalah-edge-ascii.pdf   # Compiled paper
│   ├── fig1_circle.png          # Geometric test figure
│   ├── fig2_iso_lines.png       # Isoluminant lines test figure
│   ├── fig3_checkerboard.png    # Isoluminant checkerboard figure
│   └── TTD.jpeg                 # Signature image
├── examples/
│   ├── isoluminant_test.png     # Red/Blue isoluminant test image
│   └── iso_checkerboard.png     # Red/Green isoluminant checkerboard
└── requirements.txt
```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### 1. Color-Aware Edge Detection (Recommended)
Run the script using the `color` method (or `--color` flag) to detect chromatic edges:
```bash
python src/edge_ascii.py examples/isoluminant_test.png --method color --width 60
```

### 2. Multi-Method Comparison
Generate side-by-side comparisons of Standard, Edge-Enhanced (Grayscale), and Color Tensor methods:
```bash
python src/edge_ascii.py examples/iso_checkerboard.png --compare --width 60
```

### 3. Basic Grayscale Edge Enhancement
```bash
python src/edge_ascii.py examples/test_geometric.png --method edge --width 40
```

## Course Details

**IF2123 Aljabar Linier dan Geometri**  
Program Studi Teknik Informatika  
Sekolah Teknik Elektro dan Informatika  
Institut Teknologi Bandung

## Author

**Timothy Bernard Soeharto**  
NIM: 13524092  
13524092@std.stei.itb.ac.id, berdzhart@gmail.com
