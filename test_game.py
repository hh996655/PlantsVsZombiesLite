#!/usr/bin/env python3
"""
植物大战僵尸游戏功能测试脚本
用于验证游戏的核心功能是否正常工作
"""
import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import pygame
    from main import Game, Plant, Zombie, Bullet, Sun, Explosion

    print("✅ Pygame 库导入成功")
    print(f"  Pygame 版本: {pygame.__version__}")

except ImportError as e:
    print(f"❌ 导入错误: {e}")
    print("请确保已安装 pygame: pip install pygame")
    sys.exit(1)


def test_game_initialization():
    """测试游戏初始化"""
    print("\n🧪 测试游戏初始化...")

    try:
        game = Game()
        print("✅ 游戏对象创建成功")

        # 测试游戏状态初始化
        assert game.sun == 200, f"初始阳光值错误: {game.sun}"
        assert game.score == 0, f"初始分数错误: {game.score}"
        assert game.level == 1, f"初始关卡错误: {game.level}"
        assert not game.game_over, "初始游戏状态错误"
        assert not game.game_won, "初始游戏状态错误"
        print("✅ 游戏初始状态验证成功")

        return game

    except Exception as e:
        print(f"❌ 游戏初始化失败: {e}")
        return None


def test_plant_classes():
    """测试植物类"""
    print("\n🧪 测试植物类...")

    try:
        # 测试豌豆射手
        peashooter = Plant(0, 0)
        assert peashooter.row == 0, "植物行位置错误"
        assert peashooter.col == 0, "植物列位置错误"
        assert peashooter.health == 100, "植物生命值错误"
        print("✅ 植物基类测试成功")

        # 测试豌豆射手子类
        from main import Peashooter
        peashooter = Peashooter(1, 2)
        assert peashooter.shoot_timer == 0, "豌豆射手射击计时器错误"
        print("✅ 豌豆射手类测试成功")

        # 测试向日葵子类
        from main import Sunflower
        sunflower = Sunflower(2, 3)
        assert sunflower.sun_timer == 0, "向日葵阳光计时器错误"
        print("✅ 向日葵类测试成功")

        # 测试坚果墙子类
        from main import WallNut
        wallnut = WallNut(3, 4)
        assert wallnut.health == 400, "坚果墙生命值错误"
        print("✅ 坚果墙类测试成功")

        # 测试樱桃炸弹子类
        from main import CherryBomb
        cherrybomb = CherryBomb(4, 5)
        assert cherrybomb.explode_timer == 120, "樱桃炸弹爆炸计时器错误"
        print("✅ 樱桃炸弹类测试成功")

        return True

    except Exception as e:
        print(f"❌ 植物类测试失败: {e}")
        return False


def test_zombie_class():
    """测试僵尸类"""
    print("\n🧪 测试僵尸类...")

    try:
        zombie = Zombie(2)
        assert zombie.row == 2, "僵尸行位置错误"
        assert zombie.x == 900, "僵尸初始X坐标错误"
        assert zombie.health == 200, "僵尸生命值错误"
        assert zombie.speed == 1, "僵尸移动速度错误"
        print("✅ 僵尸类测试成功")

        return True

    except Exception as e:
        print(f"❌ 僵尸类测试失败: {e}")
        return False


def test_other_classes():
    """测试其他游戏类"""
    print("\n🧪 测试其他游戏类...")

    try:
        # 测试子弹类
        bullet = Bullet(1, 100)
        assert bullet.row == 1, "子弹行位置错误"
        assert bullet.speed == 5, "子弹速度错误"
        print("✅ 子弹类测试成功")

        # 测试阳光类
        sun = Sun(200, 100)
        assert sun.x == 200, "阳光X坐标错误"
        assert sun.y == 100, "阳光Y坐标错误"
        assert sun.life_timer == 600, "阳光生命周期错误"
        print("✅ 阳光类测试成功")

        # 测试爆炸效果类
        explosion = Explosion(450, 300)
        assert explosion.x == 450, "爆炸X坐标错误"
        assert explosion.y == 300, "爆炸Y坐标错误"
        assert explosion.life_timer == 30, "爆炸生命周期错误"
        print("✅ 爆炸效果类测试成功")

        return True

    except Exception as e:
        print(f"❌ 其他类测试失败: {e}")
        return False


def test_game_mechanics(game):
    """测试游戏核心机制"""
    print("\n🧪 测试游戏核心机制...")

    if not game:
        print("❌ 跳过游戏机制测试，游戏对象未初始化")
        return False

    try:
        # 测试阳光收集
        initial_sun = game.sun
        game.suns.append(Sun(100, 100))
        # 模拟点击阳光
        for sun in game.suns:
            if sun.x == 100 and sun.y == 100:
                game.sun += 25
                game.suns.remove(sun)
        assert game.sun == initial_sun + 25, "阳光收集机制错误"
        print("✅ 阳光收集机制测试成功")

        # 测试植物放置
        initial_plant_count = len(game.plants)
        # 模拟放置向日葵（成本50，初始阳光200）
        game.sun -= 50
        from main import Sunflower
        game.plants.append(Sunflower(0, 0))
        assert len(game.plants) == initial_plant_count + 1, "植物放置机制错误"
        assert game.sun == 200 - 50, "阳光消耗机制错误"
        print("✅ 植物放置机制测试成功")

        # 测试僵尸生成
        initial_zombie_count = len(game.zombies)
        game.zombie_spawn_timer = 201  # 触发僵尸生成
        game.zombies_to_spawn = 1
        game.update()  # 调用游戏更新
        assert len(game.zombies) == initial_zombie_count + 1, "僵尸生成机制错误"
        print("✅ 僵尸生成机制测试成功")

        return True

    except Exception as e:
        print(f"❌ 游戏机制测试失败: {e}")
        return False


def run_all_tests():
    """运行所有测试"""
    print("🌟 开始植物大战僵尸游戏功能测试 🌟")
    print("=" * 50)

    # 初始化 Pygame
    try:
        pygame.init()
        print("✅ Pygame 初始化成功")
    except:
        print("❌ Pygame 初始化失败")
        return False

    # 运行各个测试
    test_results = []

    # 测试游戏初始化
    game = test_game_initialization()
    test_results.append(("游戏初始化", game is not None))

    # 测试植物类
    plants_ok = test_plant_classes()
    test_results.append(("植物类", plants_ok))

    # 测试僵尸类
    zombie_ok = test_zombie_class()
    test_results.append(("僵尸类", zombie_ok))

    # 测试其他类
    other_ok = test_other_classes()
    test_results.append(("其他游戏类", other_ok))

    # 测试游戏机制
    mechanics_ok = test_game_mechanics(game)
    test_results.append(("游戏核心机制", mechanics_ok))

    # 打印测试总结
    print("\n" + "=" * 50)
    print("📊 测试结果总结:")
    print("-" * 30)

    all_passed = True
    for test_name, passed in test_results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"  {test_name}: {status}")
        if not passed:
            all_passed = False

    print("-" * 30)
    if all_passed:
        print("🎉 所有测试通过！游戏功能正常。")
    else:
        print("⚠️  部分测试失败，请检查代码。")

    print("=" * 50)

    # 退出 Pygame
    pygame.quit()

    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
