import pygame
import random
import math

pygame.init()

# НАЛАШТУВАННЯ ВІКНА

WIDTH = 1800
HEIGHT = 1000

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("HOTLINE ODESA")

clock = pygame.time.Clock()

# КОЛЬОРИ

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 60, 60)
GREEN = (50, 220, 50)
BLUE = (60, 120, 255)
YELLOW = (255, 220, 50)
GRAY = (70, 70, 70)
DARK = (20, 20, 20)
BROWN = (120, 70, 20)

font = pygame.font.SysFont("Arial", 28)

# ГРАВЕЦЬ

player_size = 40

player_x = 150
player_y = 150

player_speed = 5

player_hp = 100

# Затримка між пострілами
attack_cooldown = 0

# СПИСКИ КУЛЬ
bullets = []
enemy_bullets = []

bullet_speed = 14

# СТАН ГРИ

game_over = False
win = False

# ВОРОГИ

enemies = []

for i in range(24):

    enemy = {

        "x": random.randint(300, 1700),
        "y": random.randint(100, 900),

        "size": 40,

        # Швидкість ворога
        "speed": random.uniform(1.8, 3.2),

        # Кількість HP
        "hp": random.randint(80, 150),

        # Урон у ближньому бою
        "damage": random.randint(2, 5),

        # Дистанція бачення
        "vision": 320,

        # Чи помітив ворог гравця
        "alert": False,

        "attack_timer": 0,

        # 40% шанс що ворог має зброю
        "gun": random.random() < 0.4,

        "shoot_timer": 0,

        # Напрямок патрулювання
        "dir_x": random.choice([-1, 0, 1]),
        "dir_y": random.choice([-1, 0, 1]),

        "move_timer": random.randint(30, 140)
    }

    enemies.append(enemy)

# СТІНИ / КАРТА

walls = [

    pygame.Rect(50, 50, 1700, 20),
    pygame.Rect(50, 930, 1700, 20),

    pygame.Rect(50, 50, 20, 900),
    pygame.Rect(1730, 50, 20, 900),

    pygame.Rect(300, 50, 20, 350),
    pygame.Rect(300, 380, 300, 20),

    pygame.Rect(700, 50, 20, 350),
    pygame.Rect(700, 380, 400, 20),

    pygame.Rect(1200, 50, 20, 300),

    pygame.Rect(500, 500, 700, 20),

    pygame.Rect(500, 500, 20, 300),
    pygame.Rect(1180, 500, 20, 300),

    pygame.Rect(250, 750, 350, 20),
    pygame.Rect(1200, 750, 350, 20),

    pygame.Rect(1400, 250, 250, 20),
    pygame.Rect(1400, 250, 20, 300),

    pygame.Rect(900, 650, 400, 20),
    pygame.Rect(900, 650, 20, 200),

    pygame.Rect(1000, 150, 500, 20),
]

# ГОЛОВНИЙ ЦИКЛ ГРИ

running = True

while running:

    # 60 FPS
    clock.tick(60)

    # ПОДІЇ

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    mouse_buttons = pygame.mouse.get_pressed()

    mouse_x, mouse_y = pygame.mouse.get_pos()

    # РУХ ГРАВЦЯ

    if not game_over and not win:

        new_x = player_x
        new_y = player_y

        if keys[pygame.K_a]:
            new_x -= player_speed

        if keys[pygame.K_d]:
            new_x += player_speed

        if keys[pygame.K_w]:
            new_y -= player_speed

        if keys[pygame.K_s]:
            new_y += player_speed

        player_rect = pygame.Rect(
            new_x,
            new_y,
            player_size,
            player_size
        )

        collision = False

        # Перевірка зіткнення зі стінами
        for wall in walls:

            if player_rect.colliderect(wall):
                collision = True

        if not collision:

            player_x = new_x
            player_y = new_y

    # ПЕРЕЗАРЯДКА ПОСТРІЛУ

    if attack_cooldown > 0:
        attack_cooldown -= 1

    # СТРІЛЬБА ГРАВЦЯ

    if mouse_buttons[0] and attack_cooldown == 0:

        if not game_over and not win:

            attack_cooldown = 8

            angle = math.atan2(
                mouse_y - (player_y + player_size / 2),
                mouse_x - (player_x + player_size / 2)
            )

            bullet = {

                "x": player_x + player_size / 2,
                "y": player_y + player_size / 2,

                "dx": math.cos(angle) * bullet_speed,
                "dy": math.sin(angle) * bullet_speed,

                # Час життя кулі
                "life": 40
            }

            bullets.append(bullet)

    # ОНОВЛЕННЯ КУЛЬ ГРАВЦЯ

    for bullet in bullets[:]:

        bullet["x"] += bullet["dx"]
        bullet["y"] += bullet["dy"]

        bullet["life"] -= 1

        bullet_rect = pygame.Rect(
            bullet["x"],
            bullet["y"],
            8,
            8
        )

        remove_bullet = False

        # Перевірка стін
        for wall in walls:

            if bullet_rect.colliderect(wall):
                remove_bullet = True

        # Попадання по ворогу
        for enemy in enemies:

            enemy_rect = pygame.Rect(
                enemy["x"],
                enemy["y"],
                enemy["size"],
                enemy["size"]
            )

            if bullet_rect.colliderect(enemy_rect):

                enemy["hp"] -= 35

                enemy["alert"] = True

                remove_bullet = True

        if bullet["life"] <= 0:
            remove_bullet = True

        if remove_bullet:

            if bullet in bullets:
                bullets.remove(bullet)

    # КУЛІ ВОРОГІВ

    for bullet in enemy_bullets[:]:

        bullet["x"] += bullet["dx"]
        bullet["y"] += bullet["dy"]

        bullet["life"] -= 1

        bullet_rect = pygame.Rect(
            bullet["x"],
            bullet["y"],
            8,
            8
        )

        remove_bullet = False

        # Зіткнення зі стінами
        for wall in walls:

            if bullet_rect.colliderect(wall):
                remove_bullet = True

        player_rect = pygame.Rect(
            player_x,
            player_y,
            player_size,
            player_size
        )

        # Попадання в гравця
        if bullet_rect.colliderect(player_rect):

            player_hp -= 10

            remove_bullet = True

        if bullet["life"] <= 0:
            remove_bullet = True

        if remove_bullet:

            if bullet in enemy_bullets:
                enemy_bullets.remove(bullet)

    # AI ВОРОГІВ

    for enemy in enemies[:]:

        if enemy["hp"] <= 0:

            enemies.remove(enemy)

            continue

        distance = math.sqrt(
            (player_x - enemy["x"]) ** 2 +
            (player_y - enemy["y"]) ** 2
        )

        # Якщо гравець близько — ворог помічає його
        if distance < enemy["vision"]:
            enemy["alert"] = True

        # Якщо далеко — ворог забуває гравця
        if distance > enemy["vision"] + 200:
            enemy["alert"] = False

        enemy_new_x = enemy["x"]
        enemy_new_y = enemy["y"]

        # ПЕРЕСЛІДУВАННЯ

        if enemy["alert"]:

            dx = player_x - enemy["x"]
            dy = player_y - enemy["y"]

            dist = math.sqrt(dx * dx + dy * dy)

            if dist != 0:

                enemy_new_x += dx / dist * enemy["speed"]
                enemy_new_y += dy / dist * enemy["speed"]

            future_rect = pygame.Rect(
                enemy_new_x,
                enemy_new_y,
                enemy["size"],
                enemy["size"]
            )

            # Обхід стін
            for wall in walls:

                if future_rect.colliderect(wall):

                    enemy_new_x = enemy["x"] + random.randint(-25, 25)
                    enemy_new_y = enemy["y"] + random.randint(-25, 25)

            # СТРІЛЬБА ВОРОГІВ

            if enemy["gun"]:

                if enemy["shoot_timer"] > 0:
                    enemy["shoot_timer"] -= 1

                if enemy["shoot_timer"] == 0 and distance < 500:

                    angle = math.atan2(
                        player_y - enemy["y"],
                        player_x - enemy["x"]
                    )

                    bullet = {

                        "x": enemy["x"] + 20,
                        "y": enemy["y"] + 20,

                        "dx": math.cos(angle) * 9,
                        "dy": math.sin(angle) * 9,

                        "life": 90
                    }

                    enemy_bullets.append(bullet)

                    enemy["shoot_timer"] = random.randint(50, 120)

        # ПАТРУЛЮВАННЯ

        else:

            enemy["move_timer"] -= 1

            if enemy["move_timer"] <= 0:

                enemy["move_timer"] = random.randint(40, 200)

                enemy["dir_x"] = random.choice([-1, 0, 1])
                enemy["dir_y"] = random.choice([-1, 0, 1])

            enemy_new_x += enemy["dir_x"] * enemy["speed"]
            enemy_new_y += enemy["dir_y"] * enemy["speed"]

            patrol_rect = pygame.Rect(
                enemy_new_x,
                enemy_new_y,
                enemy["size"],
                enemy["size"]
            )

            hit_wall = False

            for wall in walls:

                if patrol_rect.colliderect(wall):
                    hit_wall = True

            if hit_wall:

                enemy["dir_x"] = random.choice([-1, 0, 1])
                enemy["dir_y"] = random.choice([-1, 0, 1])

                enemy_new_x = enemy["x"]
                enemy_new_y = enemy["y"]

        enemy_rect = pygame.Rect(
            enemy_new_x,
            enemy_new_y,
            enemy["size"],
            enemy["size"]
        )

        collision = False

        for wall in walls:

            if enemy_rect.colliderect(wall):
                collision = True

        if not collision:

            enemy["x"] = enemy_new_x
            enemy["y"] = enemy_new_y

        # АТАКА В БЛИЖНЬОМУ БОЮ

        if enemy["attack_timer"] > 0:
            enemy["attack_timer"] -= 1

        player_real_rect = pygame.Rect(
            player_x,
            player_y,
            player_size,
            player_size
        )

        if enemy_rect.colliderect(player_real_rect):

            if enemy["attack_timer"] == 0:

                player_hp -= enemy["damage"]

                enemy["attack_timer"] = 25

    # ПЕРЕМОГА / ПРОГРАШ

    if player_hp <= 0:
        game_over = True

    if len(enemies) == 0:
        win = True

    # МАЛЮВАННЯ

    screen.fill(DARK)

    pygame.draw.rect(
        screen,
        GRAY,
        (50, 50, 1700, 900)
    )

    # Стіни
    for wall in walls:

        pygame.draw.rect(
            screen,
            YELLOW,
            wall
        )

    # Гравець
    pygame.draw.rect(
        screen,
        BLUE,
        (
            player_x,
            player_y,
            player_size,
            player_size
        )
    )

    # ЗБРОЯ ГРАВЦЯ

    angle = math.atan2(
        mouse_y - (player_y + player_size / 2),
        mouse_x - (player_x + player_size / 2)
    )

    weapon_x = player_x + player_size / 2
    weapon_y = player_y + player_size / 2

    weapon_end_x = weapon_x + math.cos(angle) * 35
    weapon_end_y = weapon_y + math.sin(angle) * 35

    pygame.draw.line(
        screen,
        BROWN,
        (weapon_x, weapon_y),
        (weapon_end_x, weapon_end_y),
        8
    )

    # Кулі гравця
    for bullet in bullets:

        pygame.draw.circle(
            screen,
            YELLOW,
            (
                int(bullet["x"]),
                int(bullet["y"])
            ),
            4
        )

    # Кулі ворогів
    for bullet in enemy_bullets:

        pygame.draw.circle(
            screen,
            RED,
            (
                int(bullet["x"]),
                int(bullet["y"])
            ),
            4
        )

    # ВОРОГИ
    for enemy in enemies:

        color = RED

        if enemy["gun"]:
            color = (255, 120, 120)

        pygame.draw.rect(
            screen,
            color,
            (
                enemy["x"],
                enemy["y"],
                enemy["size"],
                enemy["size"]
            )
        )

        # HP ворога
        pygame.draw.rect(
            screen,
            RED,
            (
                enemy["x"],
                enemy["y"] - 10,
                40,
                5
            )
        )

        pygame.draw.rect(
            screen,
            GREEN,
            (
                enemy["x"],
                enemy["y"] - 10,
                enemy["hp"] / 3,
                5
            )
        )

    # ЕФЕКТ ТЕМРЯВИ
    dark_surface = pygame.Surface((WIDTH, HEIGHT))

    dark_surface.fill((0, 0, 0))

    pygame.draw.circle(
        dark_surface,
        (255, 255, 255),
        (
            int(player_x + player_size / 2),
            int(player_y + player_size / 2)
        ),
        200
    )

    dark_surface.set_colorkey((255, 255, 255))

    screen.blit(dark_surface, (0, 0))

    # ІНТЕРФЕЙС

    hp_text = font.render(
        f"HP: {player_hp}",
        True,
        WHITE
    )

    screen.blit(hp_text, (20, 20))

    enemy_text = font.render(
        f"Enemies: {len(enemies)}",
        True,
        WHITE
    )

    screen.blit(enemy_text, (20, 60))

    # Підказки
    tip1 = font.render("WASD - рух", True, WHITE)
    tip2 = font.render("ЛКМ - стріляти", True, WHITE)

    screen.blit(tip1, (20, 100))
    screen.blit(tip2, (20, 140))

    # GAME OVER
    if game_over:

        text = font.render(
            "GAME OVER",
            True,
            RED
        )

        screen.blit(
            text,
            (WIDTH // 2 - 120, HEIGHT // 2)
        )

    # ПЕРЕМОГА

    if win:

        text = font.render(
            "YOU WIN",
            True,
            GREEN
        )

        screen.blit(
            text,
            (WIDTH // 2 - 80, HEIGHT // 2)
        )

    pygame.display.update()

pygame.quit()