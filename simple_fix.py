#!/usr/bin/env python3
"""
Simple resource fix script without Chinese characters
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Create necessary asset directories
asset_dirs = [
    'assets/plants',
    'assets/zombies',
    'assets/bullets',
    'assets/sun',
    'assets/backgrounds'
]

for dir_path in asset_dirs:
    os.makedirs(dir_path, exist_ok=True)
    print("Created directory:", dir_path)


def create_placeholder_image(size, color, text=None):
    """Create placeholder image"""
    img = Image.new('RGB', size, color)

    if text:
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", 16)
        except IOError:
            font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size[0] - text_width) // 2
        y = (size[1] - text_height) // 2

        draw.text((x, y), text, fill=(255, 255, 255), font=font)

    return img


# Create background image
bg_img = create_placeholder_image((900, 500), (100, 200, 100), "Lawn")
bg_img.save("assets/backgrounds/lawn.png")
print("Created background image")

# Create plant images
plants = [
    ('peashooter', (0, 255, 0), 'Pea'),
    ('sunflower', (255, 255, 0), 'Sun'),
    ('wallnut', (139, 69, 19), 'Nut'),
    ('cherrybomb', (255, 0, 0), 'Bomb')
]

for name, color, text in plants:
    img = create_placeholder_image((60, 80), color, text)
    img.save(f"assets/plants/{name}.png")
    print(f"Created plant image: {name}")

# Create zombie image
zombie_img = create_placeholder_image((80, 80), (105, 105, 105), 'Zombie')
zombie_img.save("assets/zombies/zombie.png")
print("Created zombie image")

# Create bullet image
bullet_img = create_placeholder_image((10, 5), (255, 255, 0))
bullet_img.save("assets/bullets/pea.png")
print("Created bullet image")

# Create sun image
sun_img = create_placeholder_image((30, 30), (255, 255, 0), '☀')
sun_img.save("assets/sun/sun.png")
print("Created sun image")

# Fix game code
print("Fixing game code...")

with open('main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Remove Chinese text to prevent encoding issues
content = content.replace("植物大战僵尸 - Plants vs Zombies", "Plants vs Zombies")
content = content.replace("阳光: ", "Sun: ")
content = content.replace("分数: ", "Score: ")
content = content.replace("游戏胜利!", "You Win!")
content = content.replace("游戏失败!", "Game Over!")
content = content.replace("点击屏幕重新开始", "Click to restart")

# Save fixed code
with open('main.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Game code fixed!")
print("All resources created successfully!")
print("Now run: python main.py")
