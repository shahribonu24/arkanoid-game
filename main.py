import pygame
import sys
import random

# Инициализация Pygame
pygame.init()
pygame.mixer.init()

# Размеры окна
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Arkanoid Game")
clock = pygame.time.Clock()

# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (70, 70, 255)
RED = (255, 60, 60)
GREEN = (60, 255, 60)
ORANGE = (255, 165, 0)

# Шрифты
FONT = pygame.font.SysFont("Arial", 22, bold=True)
BIG_FONT = pygame.font.SysFont("Arial", 48, bold=True)

# Платформа (Paddle)
PADDLE_WIDTH = 120
PADDLE_HEIGHT = 15
paddle_x = (WIDTH - PADDLE_WIDTH) // 2
paddle_y = HEIGHT - 30
paddle_speed = 8

# Шарик (Ball)
BALL_RADIUS = 10
ball_x = WIDTH // 2
ball_y = HEIGHT // 2
ball_dx = 5 * random.choice((1, -1))
ball_dy = -5

# Кирпичи (Bricks)
BRICK_ROWS = 4
BRICK_COLS = 8
BRICK_WIDTH = 85
BRICK_HEIGHT = 25
BRICK_PADDING = 10
BRICK_OFFSET_TOP = 60
BRICK_OFFSET_LEFT = 20

def create_bricks():
    bricks = []
    colors = [RED, ORANGE, GREEN, BLUE]
    for row in range(BRICK_ROWS):
        for col in range(BRICK_COLS):
            bx = BRICK_OFFSET_LEFT + col * (BRICK_WIDTH + BRICK_PADDING)
            by = BRICK_OFFSET_TOP + row * (BRICK_HEIGHT + BRICK_PADDING)
            rect = pygame.Rect(bx, by, BRICK_WIDTH, BRICK_HEIGHT)
            color = colors[row % len(colors)]
            bricks.append({"rect": rect, "color": color})
    return bricks

bricks = create_bricks()

# Флаги состояния
is_muted = False
game_over = False
win = False
score = 0

def reset_game():
    global ball_x, ball_y, ball_dx, ball_dy, paddle_x, bricks, game_over, win, score
    paddle_x = (WIDTH - PADDLE_WIDTH) // 2
    ball_x = WIDTH // 2
    ball_y = HEIGHT // 2
    ball_dx = 5 * random.choice((1, -1))
    ball_dy = -5
    bricks = create_bricks()
    game_over = False
    win = False
    score = 0

# Игровой цикл
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_m:
                is_muted = not is_muted
            # Перезапуск по кнопке R
            if event.key == pygame.K_r and (game_over or win):
                reset_game()

    # Движение платформы
    keys = pygame.key.get_pressed()
    if not game_over and not win:
        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and paddle_x > 0:
            paddle_x -= paddle_speed
        if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and paddle_x < WIDTH - PADDLE_WIDTH:
            paddle_x += paddle_speed

        # Движение шарика
        ball_x += ball_dx
        ball_y += ball_dy

        # Отскок от стен
        if ball_x - BALL_RADIUS <= 0 or ball_x + BALL_RADIUS >= WIDTH:
            ball_dx *= -1

        # Отскок от потолка
        if ball_y - BALL_RADIUS <= 0:
            ball_dy *= -1

        # Проигрыш (падение шарика за нижний край)
        if ball_y + BALL_RADIUS >= HEIGHT:
            game_over = True

        # Отскок от платформы
        paddle_rect = pygame.Rect(paddle_x, paddle_y, PADDLE_WIDTH, PADDLE_HEIGHT)
        ball_rect = pygame.Rect(ball_x - BALL_RADIUS, ball_y - BALL_RADIUS, BALL_RADIUS * 2, BALL_RADIUS * 2)

        if ball_rect.colliderect(paddle_rect) and ball_dy > 0:
            ball_dy *= -1

        # Разрушение блоков
        for brick in bricks[:]:
            if ball_rect.colliderect(brick["rect"]):
                ball_dy *= -1
                bricks.remove(brick)
                score += 10
                break

        if len(bricks) == 0:
            win = True

    # --- Отрисовка ---
    screen.fill(BLACK)

    # Статус Mute
    mute_text = f"Mute (Press M): {'ON' if is_muted else 'OFF'}"
    mute_surface = FONT.render(mute_text, True, WHITE)
    screen.blit(mute_surface, (15, 15))

    # Очки
    score_surface = FONT.render(f"Score: {score}", True, WHITE)
    screen.blit(score_surface, (WIDTH - 120, 15))

    # Отрисовка элементов
    for brick in bricks:
        pygame.draw.rect(screen, brick["color"], brick["rect"])

    pygame.draw.rect(screen, BLUE, (paddle_x, paddle_y, PADDLE_WIDTH, PADDLE_HEIGHT))
    pygame.draw.circle(screen, WHITE, (int(ball_x), int(ball_y)), BALL_RADIUS)

    # Экран проигрыша (YOU LOSE)
    if game_over:
        lose_surface = BIG_FONT.render("YOU LOSE", True, RED)
        restart_surface = FONT.render("Press 'R' to Restart", True, WHITE)
        
        lose_rect = lose_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
        restart_rect = restart_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30))
        
        screen.blit(lose_surface, lose_rect)
        screen.blit(restart_surface, restart_rect)

    # Экран победы (YOU WIN)
    elif win:
        win_surface = BIG_FONT.render("YOU WIN!", True, GREEN)
        restart_surface = FONT.render("Press 'R' to Restart", True, WHITE)
        
        win_rect = win_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
        restart_rect = restart_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30))
        
        screen.blit(win_surface, win_rect)
        screen.blit(restart_surface, restart_rect)

    pygame.display.flip()
    clock.tick(60)