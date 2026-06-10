import pygame
import random
from enum import Enum
from collections import deque

# 初始化 Pygame
pygame.init()

# 定义方向
class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

# 游戏配置
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
GRID_SIZE = 20
FPS = 10

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)

class Snake:
    """蛇类"""
    def __init__(self):
        # 蛇的初始位置（中间）
        self.body = deque([
            (WINDOW_WIDTH // (2 * GRID_SIZE), WINDOW_HEIGHT // (2 * GRID_SIZE)),
            (WINDOW_WIDTH // (2 * GRID_SIZE) - 1, WINDOW_HEIGHT // (2 * GRID_SIZE)),
            (WINDOW_WIDTH // (2 * GRID_SIZE) - 2, WINDOW_HEIGHT // (2 * GRID_SIZE))
        ])
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
    
    def update(self):
        """更新蛇的位置"""
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        dx, dy = self.direction.value
        
        # 新的头位置
        new_head = (head_x + dx, head_y + dy)
        
        # 检查是否撞墙
        if not self._is_valid_position(new_head):
            return False
        
        # 检查是否撞到自己
        if new_head in self.body:
            return False
        
        # 添加新头
        self.body.appendleft(new_head)
        # 移除尾部（如果没有吃到食物，会自动移除）
        self.body.pop()
        
        return True
    
    def _is_valid_position(self, pos):
        """检查位置是否有效（不超出边界）"""
        x, y = pos
        return 0 <= x < WINDOW_WIDTH // GRID_SIZE and 0 <= y < WINDOW_HEIGHT // GRID_SIZE
    
    def grow(self):
        """蛇吃到食物后增长"""
        head_x, head_y = self.body[0]
        dx, dy = self.direction.value
        new_head = (head_x + dx, head_y + dy)
        self.body.appendleft(new_head)
    
    def set_direction(self, direction):
        """设置蛇的方向（防止180度掉头）"""
        # 不允许直接反向
        if (direction.value[0] * -1, direction.value[1] * -1) != self.direction.value:
            self.next_direction = direction

class Food:
    """食物类"""
    def __init__(self):
        self.position = self._generate_position()
    
    def _generate_position(self):
        """生成随机食物位置"""
        x = random.randint(0, WINDOW_WIDTH // GRID_SIZE - 1)
        y = random.randint(0, WINDOW_HEIGHT // GRID_SIZE - 1)
        return (x, y)
    
    def respawn(self):
        """食物被吃掉后重新生成"""
        self.position = self._generate_position()

class Game:
    """游戏主类"""
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("贪吃蛇游戏")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.running = True
        self.game_over = False
    
    def handle_events(self):
        """处理事件（按键、关闭窗口等）"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                else:
                    # 方向控制
                    if event.key == pygame.K_UP:
                        self.snake.set_direction(Direction.UP)
                    elif event.key == pygame.K_DOWN:
                        self.snake.set_direction(Direction.DOWN)
                    elif event.key == pygame.K_LEFT:
                        self.snake.set_direction(Direction.LEFT)
                    elif event.key == pygame.K_RIGHT:
                        self.snake.set_direction(Direction.RIGHT)
    
    def update(self):
        """更新游戏状态"""
        if not self.game_over:
            # 更新蛇的位置
            if not self.snake.update():
                self.game_over = True
                return
            
            # 检查是否吃到食物
            if self.snake.body[0] == self.food.position:
                self.snake.grow()
                self.food.respawn()
                self.score += 10
    
    def draw(self):
        """绘制游戏画面"""
        self.screen.fill(BLACK)
        
        # 绘制蛇
        for i, (x, y) in enumerate(self.snake.body):
            rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            if i == 0:  # 蛇头用不同颜色
                pygame.draw.rect(self.screen, GREEN, rect)
            else:
                pygame.draw.rect(self.screen, WHITE, rect)
            pygame.draw.rect(self.screen, BLACK, rect, 1)  # 边框
        
        # 绘制食物
        food_rect = pygame.Rect(
            self.food.position[0] * GRID_SIZE,
            self.food.position[1] * GRID_SIZE,
            GRID_SIZE,
            GRID_SIZE
        )
        pygame.draw.rect(self.screen, RED, food_rect)
        
        # 显示分数
        score_text = self.font.render(f"Score: {self.score}", True, YELLOW)
        self.screen.blit(score_text, (10, 10))
        
        # 如果游戏结束，显示提示
        if self.game_over:
            game_over_text = self.font.render("游戏结束！按空格键重新开始", True, RED)
            text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(game_over_text, text_rect)
        
        pygame.display.flip()
    
    def reset_game(self):
        """重置游戏"""
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.game_over = False
    
    def run(self):
        """游戏主循环"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()

# 运行游戏
if __name__ == "__main__":
    game = Game()
    game.run()
