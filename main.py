#!/usr/bin/env python3
import pygame
import sys
import random

# 游戏常量
WIDTH = 900
HEIGHT = 600
GRID_ROWS = 5
GRID_COLS = 9
CELL_WIDTH = WIDTH // GRID_COLS
CELL_HEIGHT = (HEIGHT - 100) // GRID_ROWS  # 顶部100像素用于UI

# 颜色常量
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
GRAY = (128, 128, 128)

# 植物成本
PLANT_COSTS = {
    'peashooter': 100,
    'sunflower': 50,
    'wallnut': 50,
    'cherrybomb': 150
}


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Plants vs Zombies")

        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)

        # 游戏状态
        self.sun = 200  # 初始阳光
        self.score = 0
        self.game_over = False
        self.game_won = False
        self.selected_plant = None

        # 游戏对象列表
        self.plants = []
        self.zombies = []
        self.bullets = []
        self.suns = []
        self.explosions = []

        # 植物卡片冷却
        self.plant_cooldowns = {
            'peashooter': 0,
            'sunflower': 0,
            'wallnut': 0,
            'cherrybomb': 0
        }

        # 加载资源
        self.load_resources()

        # 初始化关卡
        self.level = 1
        self.zombie_spawn_timer = 0
        self.zombies_to_spawn = 15

    def load_resources(self):
        """加载游戏资源（图片和音效）"""
        try:
            # 背景图片
            self.background = pygame.image.load('assets/backgrounds/lawn.png')
            self.background = pygame.transform.scale(self.background, (WIDTH, HEIGHT - 100))

            # 植物图片
            self.plant_images = {
                'peashooter': pygame.image.load('assets/plants/peashooter.png'),
                'sunflower': pygame.image.load('assets/plants/sunflower.png'),
                'wallnut': pygame.image.load('assets/plants/wallnut.png'),
                'cherrybomb': pygame.image.load('assets/plants/cherrybomb.png')
            }

            # 僵尸图片
            self.zombie_image = pygame.image.load('assets/zombies/zombie.png')

            # 子弹图片
            self.bullet_image = pygame.image.load('assets/bullets/pea.png')

            # 阳光图片
            self.sun_image = pygame.image.load('assets/sun/sun.png')

            # 音效（可选）
            # self.shoot_sound = pygame.mixer.Sound('assets/sounds/shoot.wav')
            # self.plant_sound = pygame.mixer.Sound('assets/sounds/plant.wav')

        except Exception as e:
            print(f"资源加载失败: {e}")
            # 使用占位符
            self.background = pygame.Surface((WIDTH, HEIGHT - 100))
            self.background.fill((100, 200, 100))

            # 创建简单的占位符图片
            self.plant_images = {}
            for plant in PLANT_COSTS.keys():
                img = pygame.Surface((CELL_WIDTH - 20, CELL_HEIGHT - 20))
                img.fill(GREEN)
                self.plant_images[plant] = img

            self.zombie_image = pygame.Surface((CELL_WIDTH - 20, CELL_HEIGHT - 20))
            self.zombie_image.fill(GRAY)

            self.bullet_image = pygame.Surface((10, 5))
            self.bullet_image.fill(YELLOW)

            self.sun_image = pygame.Surface((30, 30))
            self.sun_image.fill(YELLOW)

    def handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.game_over or self.game_won:
                    # 点击重新开始
                    self.__init__()
                    return

                x, y = pygame.mouse.get_pos()

                # 处理植物卡片点击
                if y < 100:
                    self.handle_plant_selection(x, y)
                else:
                    # 处理网格点击（放置植物）
                    self.handle_grid_click(x, y)

                # 处理阳光收集
                self.handle_sun_collection(x, y)

    def handle_plant_selection(self, x, y):
        """处理植物卡片选择"""
        card_width = 80
        card_spacing = 10
        start_x = 20

        for i, (plant_name, cost) in enumerate(PLANT_COSTS.items()):
            card_x = start_x + i * (card_width + card_spacing)

            if card_x <= x <= card_x + card_width:
                # 检查阳光是否足够和冷却时间
                if self.sun >= cost and self.plant_cooldowns[plant_name] == 0:
                    self.selected_plant = plant_name

    def handle_grid_click(self, x, y):
        """处理网格点击放置植物"""
        if not self.selected_plant:
            return

        # 计算网格位置
        col = x // CELL_WIDTH
        row = (y - 100) // CELL_HEIGHT

        # 检查是否在有效网格范围内
        if 0 <= col < GRID_COLS and 0 <= row < GRID_ROWS:
            # 检查该位置是否已有植物
            plant_exists = False
            for plant in self.plants:
                if plant.row == row and plant.col == col:
                    plant_exists = True
                    break

            if not plant_exists:
                # 消耗阳光并放置植物
                cost = PLANT_COSTS[self.selected_plant]
                self.sun -= cost

                # 创建植物实例
                if self.selected_plant == 'peashooter':
                    plant = Peashooter(row, col)
                elif self.selected_plant == 'sunflower':
                    plant = Sunflower(row, col)
                elif self.selected_plant == 'wallnut':
                    plant = WallNut(row, col)
                elif self.selected_plant == 'cherrybomb':
                    plant = CherryBomb(row, col)

                self.plants.append(plant)

                # 设置冷却时间
                self.plant_cooldowns[self.selected_plant] = 300  # 5秒冷却

                # 取消选择
                self.selected_plant = None

    def handle_sun_collection(self, x, y):
        """处理阳光收集"""
        to_remove = []
        for sun in self.suns:
            if sun.rect.collidepoint(x, y):
                self.sun += 25
                to_remove.append(sun)

        for sun in to_remove:
            self.suns.remove(sun)

    def update(self):
        """更新游戏状态"""
        if self.game_over or self.game_won:
            return

        # 更新植物
        for plant in self.plants:
            plant.update(self)

        # 更新僵尸
        for zombie in self.zombies:
            zombie.update(self)

        # 更新子弹
        for bullet in self.bullets:
            bullet.update(self)

        # 更新阳光
        for sun in self.suns:
            sun.update(self)

        # 更新爆炸效果
        for explosion in self.explosions:
            explosion.update(self)

        # 更新植物冷却
        for plant_name in self.plant_cooldowns.keys():
            if self.plant_cooldowns[plant_name] > 0:
                self.plant_cooldowns[plant_name] -= 1

        # 生成阳光（天空掉落）
        if random.randint(0, 600) == 0:
            self.suns.append(Sun(random.randint(0, WIDTH - 30), 0))

        # 生成僵尸
        self.zombie_spawn_timer += 1
        if self.zombie_spawn_timer > 200 and self.zombies_to_spawn > 0:
            row = random.randint(0, GRID_ROWS - 1)
            self.zombies.append(Zombie(row))
            self.zombies_to_spawn -= 1
            self.zombie_spawn_timer = 0

        # 检查胜利条件
        if self.zombies_to_spawn == 0 and len(self.zombies) == 0:
            self.game_won = True

        # 检查失败条件（僵尸到达左侧）
        for zombie in self.zombies:
            if zombie.x < 0:
                self.game_over = True

    def draw(self):
        """绘制游戏界面"""
        self.screen.fill(WHITE)

        # 绘制背景
        self.screen.blit(self.background, (0, 100))

        # 绘制网格
        self.draw_grid()

        # 绘制植物
        for plant in self.plants:
            plant.draw(self)

        # 绘制僵尸
        for zombie in self.zombies:
            zombie.draw(self)

        # 绘制子弹
        for bullet in self.bullets:
            bullet.draw(self)

        # 绘制阳光
        for sun in self.suns:
            sun.draw(self)

        # 绘制爆炸效果
        for explosion in self.explosions:
            explosion.draw(self)

        # 绘制UI
        self.draw_ui()

        # 绘制游戏结束/胜利界面
        if self.game_over or self.game_won:
            self.draw_game_result()

        pygame.display.flip()

    def draw_grid(self):
        """绘制网格线"""
        for row in range(GRID_ROWS + 1):
            y = 100 + row * CELL_HEIGHT
            pygame.draw.line(self.screen, GRAY, (0, y), (WIDTH, y), 1)

        for col in range(GRID_COLS + 1):
            x = col * CELL_WIDTH
            pygame.draw.line(self.screen, GRAY, (x, 100), (x, HEIGHT), 1)

    def draw_ui(self):
        """绘制UI元素"""
        # 显示阳光数量
        sun_text = self.font.render(f"Sun: {self.sun}", True, YELLOW)
        self.screen.blit(sun_text, (WIDTH - 200, 20))

        # 显示分数
        score_text = self.font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (WIDTH - 200, 50))

        # 绘制植物卡片
        self.draw_plant_cards()

    def draw_plant_cards(self):
        """绘制植物选择卡片"""
        card_width = 80
        card_height = 80
        card_spacing = 10
        start_x = 20
        start_y = 10

        for i, (plant_name, cost) in enumerate(PLANT_COSTS.items()):
            card_x = start_x + i * (card_width + card_spacing)
            card_y = start_y

            # 卡片背景
            if self.selected_plant == plant_name:
                pygame.draw.rect(self.screen, (0, 255, 0), (card_x - 5, card_y - 5, card_width + 10, card_height + 10), 3)

            # 检查是否可以购买
            if self.sun >= cost and self.plant_cooldowns[plant_name] == 0:
                pygame.draw.rect(self.screen, (200, 200, 200), (card_x, card_y, card_width, card_height))
            else:
                pygame.draw.rect(self.screen, (100, 100, 100), (card_x, card_y, card_width, card_height))

            # 植物图片
            plant_img = self.plant_images[plant_name]
            img_size = (card_width - 20, card_height - 40)
            scaled_img = pygame.transform.scale(plant_img, img_size)
            self.screen.blit(scaled_img, (card_x + 10, card_y + 10))

            # 显示成本
            cost_text = self.font.render(str(cost), True, BLACK)
            self.screen.blit(cost_text, (card_x + card_width // 2 - cost_text.get_width() // 2, card_y + card_height - 30))

            # 显示冷却时间
            if self.plant_cooldowns[plant_name] > 0:
                cooldown_text = self.font.render(str(self.plant_cooldowns[plant_name] // 60), True, RED)
                self.screen.blit(cooldown_text, (card_x + card_width - 25, card_y + 5))

    def draw_game_result(self):
        """绘制游戏结束或胜利界面"""
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))

        if self.game_won:
            result_text = self.font.render("You Win!", True, GREEN)
        else:
            result_text = self.font.render("Game Over!", True, RED)

        score_text = self.font.render(f"最终Score: {self.score}", True, WHITE)
        restart_text = self.font.render("Click to restart", True, WHITE)

        # 居中显示
        self.screen.blit(result_text, (WIDTH // 2 - result_text.get_width() // 2, HEIGHT // 2 - 80))
        self.screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 40))
        self.screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2))

    def run(self):
        """游戏主循环"""
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)  # 60 FPS


# 植物基类
class Plant:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = col * CELL_WIDTH
        self.y = 100 + row * CELL_HEIGHT
        self.health = 100  # 默认生命值

    def update(self, game):
        pass

    def draw(self, game):
        # 绘制植物
        img = game.plant_images[self.__class__.__name__.lower()]
        img_size = (CELL_WIDTH - 20, CELL_HEIGHT - 20)
        scaled_img = pygame.transform.scale(img, img_size)
        game.screen.blit(scaled_img, (self.x + 10, self.y + 10))

        # 绘制生命值条
        if self.health < 100:
            bar_width = CELL_WIDTH - 20
            bar_height = 5
            health_percent = self.health / 100
            pygame.draw.rect(game.screen, RED, (self.x + 10, self.y + 5, bar_width, bar_height))
            pygame.draw.rect(game.screen, GREEN, (self.x + 10, self.y + 5, bar_width * health_percent, bar_height))


# 豌豆射手类
class Peashooter(Plant):
    def __init__(self, row, col):
        super().__init__(row, col)
        self.shoot_timer = 0

    def update(self, game):
        self.shoot_timer += 1

        # 每1.5秒发射一次豌豆
        if self.shoot_timer >= 90:
            game.bullets.append(Bullet(self.row, self.x + CELL_WIDTH))
            self.shoot_timer = 0


# 向日葵类
class Sunflower(Plant):
    def __init__(self, row, col):
        super().__init__(row, col)
        self.sun_timer = 0

    def update(self, game):
        self.sun_timer += 1

        # 每8秒产生一个阳光
        if self.sun_timer >= 480:
            game.suns.append(Sun(self.x + CELL_WIDTH // 2, self.y + CELL_HEIGHT // 2))
            self.sun_timer = 0


# 坚果墙类
class WallNut(Plant):
    def __init__(self, row, col):
        super().__init__(row, col)
        self.health = 400  # 更高的生命值


# 樱桃炸弹类
class CherryBomb(Plant):
    def __init__(self, row, col):
        super().__init__(row, col)
        self.explode_timer = 120  # 2秒后爆炸

    def update(self, game):
        self.explode_timer -= 1

        if self.explode_timer <= 0:
            # 爆炸，清除3x3范围内的僵尸
            game.explosions.append(Explosion(self.x + CELL_WIDTH // 2, self.y + CELL_HEIGHT // 2))

            # 伤害范围内的僵尸
            for zombie in game.zombies:
                dx = zombie.x - (self.x + CELL_WIDTH // 2)
                dy = zombie.y - (self.y + CELL_HEIGHT // 2)
                if abs(dx) < CELL_WIDTH * 1.5 and abs(dy) < CELL_HEIGHT * 1.5:
                    zombie.health = 0

            # 移除樱桃炸弹
            game.plants.remove(self)


# 僵尸类
class Zombie:
    def __init__(self, row):
        self.row = row
        self.x = WIDTH
        self.y = 100 + row * CELL_HEIGHT + (CELL_HEIGHT - 80) // 2
        self.health = 200
        self.speed = 1
        self.attack_timer = 0
        self.target_plant = None

    def update(self, game):
        if self.health <= 0:
            game.zombies.remove(self)
            game.score += 100
            return

        # 寻找目标植物
        self.target_plant = None
        for plant in game.plants:
            if plant.row == self.row and plant.x < self.x < plant.x + CELL_WIDTH + 50:
                self.target_plant = plant
                break

        if self.target_plant:
            # 攻击植物
            self.attack_timer += 1
            if self.attack_timer >= 60:  # 每秒攻击一次
                self.target_plant.health -= 20
                self.attack_timer = 0

                if self.target_plant.health <= 0:
                    game.plants.remove(self.target_plant)
        else:
            # 移动
            self.x -= self.speed

    def draw(self, game):
        # 绘制僵尸
        img = pygame.transform.scale(game.zombie_image, (80, 80))
        game.screen.blit(img, (self.x, self.y))

        # 绘制生命值条
        if self.health < 200:
            bar_width = 80
            bar_height = 5
            health_percent = self.health / 200
            pygame.draw.rect(game.screen, RED, (self.x, self.y - 10, bar_width, bar_height))
            pygame.draw.rect(game.screen, GREEN, (self.x, self.y - 10, bar_width * health_percent, bar_height))


# 子弹类
class Bullet:
    def __init__(self, row, x):
        self.row = row
        self.x = x
        self.y = 100 + row * CELL_HEIGHT + CELL_HEIGHT // 2 - 2
        self.speed = 5

    def update(self, game):
        self.x += self.speed

        if self.x > WIDTH:
            game.bullets.remove(self)
            return

        # 碰撞检测
        for zombie in game.zombies:
            if zombie.row == self.row:
                if zombie.x < self.x < zombie.x + 80:
                    zombie.health -= 50
                    game.bullets.remove(self)
                    return

    def draw(self, game):
        img = pygame.transform.scale(game.bullet_image, (10, 5))
        game.screen.blit(img, (self.x, self.y))


# 阳光类
class Sun:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 1
        self.life_timer = 600  # 10秒后消失

    def update(self, game):
        self.y += self.speed
        self.life_timer -= 1

        if self.life_timer <= 0:
            game.suns.remove(self)
            return

        if self.y > HEIGHT:
            game.suns.remove(self)

    def draw(self, game):
        img = pygame.transform.scale(game.sun_image, (30, 30))
        game.screen.blit(img, (self.x, self.y))

        # 获取 rect 用于碰撞检测
        self.rect = img.get_rect(topleft=(self.x, self.y))


# 爆炸效果类
class Explosion:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.life_timer = 30  # 0.5秒后消失
        self.size = 0

    def update(self, game):
        self.life_timer -= 1
        self.size = (30 - self.life_timer) * 2

        if self.life_timer <= 0:
            game.explosions.remove(self)

    def draw(self, game):
        # 绘制爆炸圆圈
        pygame.draw.circle(game.screen, YELLOW, (self.x, self.y), self.size // 2, 3)
        pygame.draw.circle(game.screen, RED, (self.x, self.y), self.size // 4)


if __name__ == "__main__":
    game = Game()
    game.run()
