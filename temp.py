import os
import cairosvg

# Path to your cburnett directory
input_dir = "cburnett"
output_dir = "cburnett_png"

# Create output directory if it doesn't exist
os.makedirs(output_dir, exist_ok=True)

# Convert all SVG files to PNG
for filename in os.listdir(input_dir):
    if filename.lower().endswith(".svg"):
        svg_path = os.path.join(input_dir, filename)
        png_path = os.path.join(output_dir, filename.replace(".svg", ".png"))
        cairosvg.svg2png(url=svg_path, write_to=png_path)
        print(f"Converted {filename} → {png_path}")

print("All SVGs converted to PNG!")
