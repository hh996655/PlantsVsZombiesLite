#!/usr/bin/env python3
"""
修复植物大战僵尸游戏资源问题的脚本
- 创建临时图片资源
- 修复中文显示问题
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 确保assets目录存在
asset_dirs = [
    'assets/plants',
    'assets/zombies',
    'assets/bullets',
    'assets/sun',
    'assets/backgrounds'
]

for dir_path in asset_dirs:
    os.makedirs(dir_path, exist_ok=True)
    print(f"✓ 创建目录: {dir_path}")


def create_placeholder_image(size, color, text=None):
    """创建占位符图片"""
    img = Image.new('RGB', size, color)

    if text:
        draw = ImageDraw.Draw(img)
        try:
            # 尝试使用系统字体
            font = ImageFont.truetype("arial.ttf", 16)
        except IOError:
            # 如果没有arial字体，使用默认字体
            font = ImageFont.load_default()

        # 计算文字位置（居中）
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size[0] - text_width) // 2
        y = (size[1] - text_height) // 2

        draw.text((x, y), text, fill=(255, 255, 255), font=font)

    return img


def create_all_assets():
    """创建所有必要的临时资源"""
    print("\n正在创建临时图片资源...")

    # 创建背景图片 (900x500)
    bg_img = create_placeholder_image((900, 500), (100, 200, 100), "草坪背景")
    bg_img.save("assets/backgrounds/lawn.png")
    print("✓ 创建背景图片: assets/backgrounds/lawn.png")

    # 创建植物图片 (60x80)
    plants = [
        ('peashooter', (0, 255, 0), '豌豆射手'),
        ('sunflower', (255, 255, 0), '向日葵'),
        ('wallnut', (139, 69, 19), '坚果墙'),
        ('cherrybomb', (255, 0, 0), '樱桃炸弹')
    ]

    for plant_name, color, text in plants:
        img = create_placeholder_image((60, 80), color, text)
        img.save(f"assets/plants/{plant_name}.png")
        print(f"✓ 创建植物图片: assets/plants/{plant_name}.png")

    # 创建僵尸图片 (80x80)
    zombie_img = create_placeholder_image((80, 80), (105, 105, 105), '僵尸')
    zombie_img.save("assets/zombies/zombie.png")
    print("✓ 创建僵尸图片: assets/zombies/zombie.png")

    # 创建子弹图片 (10x5)
    bullet_img = create_placeholder_image((10, 5), (255, 255, 0), '')
    bullet_img.save("assets/bullets/pea.png")
    print("✓ 创建子弹图片: assets/bullets/pea.png")

    # 创建阳光图片 (30x30)
    sun_img = create_placeholder_image((30, 30), (255, 255, 0), '☀')
    sun_img.save("assets/sun/sun.png")
    print("✓ 创建阳光图片: assets/sun/sun.png")

    print("\n所有临时资源创建完成！")


def fix_game_code():
    """修复游戏代码中的中文显示和资源问题"""
    print("\n正在修复游戏代码...")

    # 读取游戏主文件
    with open('main.py', 'r', encoding='utf-8') as f:
        content = f.read()

    # 修复中文显示问题
    # 移除或修改可能导致乱码的中文字符
    content = content.replace("植物大战僵尸 - Plants vs Zombies", "Plants vs Zombies")
    content = content.replace("阳光: ", "Sun: ")
    content = content.replace("分数: ", "Score: ")
    content = content.replace("游戏胜利!", "You Win!")
    content = content.replace("游戏失败!", "Game Over!")
    content = content.replace("点击屏幕重新开始", "Click to restart")

    # 保存修复后的代码
    with open('main.py', 'w', encoding='utf-8') as f:
        f.write(content)

    print("✓ 游戏代码修复完成！")


if __name__ == "__main__":
    print("🌟 修复植物大战僵尸游戏资源问题 🌟")
    print("=" * 50)

    try:
        # 检查是否安装了Pillow库
        import PIL
        print(f"✓ Pillow库已安装 (版本: {PIL.__version__})")

        # 创建资源
        create_all_assets()

        # 修复游戏代码
        fix_game_code()

        print("\n" + "=" * 50)
        print("🎉 修复完成！")
        print("现在可以运行游戏了: python main.py")
        print("=" * 50)

    except ImportError as e:
        print(f"❌ 缺少必要的库: {e}")
        print("请安装Pillow库: pip install pillow")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 修复过程中出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
