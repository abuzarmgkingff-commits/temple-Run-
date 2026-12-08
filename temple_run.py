import random
import pygame

# Initialize Pygame
pygame.init()

# Screen & Window Settings
WIDTH, HEIGHT = 480, 720
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ABUZAR - Temple Run")
clock = pygame.time.Clock()

# Colors
SAND_BG = (194, 154, 108)
PATH_STONE = (214, 196, 165)
PATH_BORDER = (120, 92, 58)
MOSS_GREEN = (34, 120, 72)
DARK_MOSS = (20, 78, 46)
GOLD = (250, 204, 21)
GOLD_DARK = (180, 130, 12)
CRIMSON = (220, 38, 38)
CYAN = (56, 189, 248)
WHITE = (255, 255, 255)
DARK_PANEL = (15, 23, 42)
RUNNER_SHIRT = (37, 99, 235)
RUNNER_SKIN = (245, 196, 150)

# 3-Lane Track Geometry
NUM_LANES = 3
TRACK_LEFT = 90
TRACK_RIGHT = WIDTH - 90
TRACK_WIDTH = TRACK_RIGHT - TRACK_LEFT
LANE_WIDTH = TRACK_WIDTH // NUM_LANES
LANE_CENTERS = [
    TRACK_LEFT + LANE_WIDTH * 0 + LANE_WIDTH // 2,
    TRACK_LEFT + LANE_WIDTH * 1 + LANE_WIDTH // 2,
    TRACK_LEFT + LANE_WIDTH * 2 + LANE_WIDTH // 2,
]

# Fonts
font_title = pygame.font.SysFont("segoeui", 36, bold=True)
font_hud = pygame.font.SysFont("segoeui", 20, bold=True)
font_small = pygame.font.SysFont("segoeui", 16)


def draw_temple_track(surface, offset):
    surface.fill(SAND_BG)

    # Decorative jungle border strips
    pygame.draw.rect(surface, DARK_MOSS, (0, 0, TRACK_LEFT - 14, HEIGHT))
    pygame.draw.rect(surface, DARK_MOSS, (TRACK_RIGHT + 14, 0, WIDTH - (TRACK_RIGHT + 14), HEIGHT))
    pygame.draw.rect(surface, MOSS_GREEN, (0, 0, TRACK_LEFT - 24, HEIGHT))
    pygame.draw.rect(surface, MOSS_GREEN, (TRACK_RIGHT + 24, 0, WIDTH - (TRACK_RIGHT + 24), HEIGHT))

    # Main stone temple path
    pygame.draw.rect(surface, PATH_BORDER, (TRACK_LEFT - 10, 0, TRACK_WIDTH + 20, HEIGHT))
    pygame.draw.rect(surface, PATH_STONE, (TRACK_LEFT, 0, TRACK_WIDTH, HEIGHT))

    # Scrolling stone slabs
    slab_h = 48
    for y in range(-slab_h, HEIGHT + slab_h, slab_h):
        sy = y + int(offset % slab_h)
        pygame.draw.line(surface, (176, 155, 122), (TRACK_LEFT, sy), (TRACK_RIGHT, sy), 2)

    # Lane guide markers
    for i in range(1, NUM_LANES):
        lx = TRACK_LEFT + i * LANE_WIDTH
        for y in range(-60, HEIGHT + 60, 60):
            ly = y + int(offset % 60)
            pygame.draw.line(surface, (158, 136, 102), (lx, ly), (lx, ly + 28), 2)


def draw_runner(surface, x, y, jump_z, sliding, leg_phase):
    # Ground shadow shrinks slightly when jumping
    shadow_scale = max(0.55, 1.0 - jump_z / 180.0)
    sw = int(34 * shadow_scale)
    sh = int(14 * shadow_scale)
    pygame.draw.ellipse(surface, (45, 35, 22), (x - sw // 2, y + 18, sw, sh))

    ry = y - int(jump_z)

    if sliding:
        # Low slide pose
        pygame.draw.rect(surface, RUNNER_SHIRT, (x - 18, ry + 4, 26, 14), border_radius=6)
        pygame.draw.rect(surface, DARK_PANEL, (x + 4, ry + 8, 16, 10), border_radius=4)
        pygame.draw.circle(surface, RUNNER_SKIN, (x - 20, ry + 9), 8)
    else:
        # Animated running legs
        swing = int(9 * pygame.math.Vector2(1, 0).rotate(leg_phase).x)
        pygame.draw.line(surface, DARK_PANEL, (x - 5, ry + 8), (x - 7 - swing, ry + 22), 5)
        pygame.draw.line(surface, DARK_PANEL, (x + 5, ry + 8), (x + 7 + swing, ry + 22), 5)

        # Torso
        pygame.draw.rect(surface, RUNNER_SHIRT, (x - 11, ry - 8, 22, 18), border_radius=6)

        # Head
        pygame.draw.circle(surface, RUNNER_SKIN, (x, ry - 16), 9)
        # Headband
        pygame.draw.rect(surface, CRIMSON, (x - 9, ry - 20, 18, 4), border_radius=2)


def draw_obstacle(surface, obs):
    cx = LANE_CENTERS[obs["lane"]]
    y = obs["y"]

    if obs["kind"] == "barrier":
        # Low barrier: jump over it
        pygame.draw.rect(surface, (92, 64, 38), (cx - 32, y - 10, 64, 20), border_radius=5)
        pygame.draw.line(surface, CRIMSON, (cx - 26, y - 5), (cx + 26, y + 5), 4)
        pygame.draw.line(surface, GOLD, (cx - 26, y + 5), (cx + 26, y - 5), 4)
    elif obs["kind"] == "arch":
        # Overhead stone beam: slide under it
        pygame.draw.rect(surface, (71, 85, 105), (cx - 36, y - 34, 72, 24), border_radius=4)
        pygame.draw.rect(surface, (30, 41, 59), (cx - 32, y - 12, 10, 16))
        pygame.draw.rect(surface, (30, 41, 59), (cx + 22, y - 12, 10, 16))
    else:
        # Carved idol pillar: dodge left/right
        pygame.draw.rect(surface, (51, 65, 85), (cx - 24, y - 24, 48, 40), border_radius=7)
        pygame.draw.rect(surface, GOLD, (cx - 16, y - 16, 32, 10), border_radius=3)
        pygame.draw.circle(surface, CRIMSON, (cx - 8, y - 2), 3)
        pygame.draw.circle(surface, CRIMSON, (cx + 8, y - 2), 3)


def main():
    runner_y = HEIGHT - 125
    current_lane = 1
    runner_x = float(LANE_CENTERS[current_lane])

    jump_z = 0.0
    jump_vel = 0.0
    slide_timer = 0

    speed = 6.5
    road_offset = 0.0
    score = 0
    coins = 0
    best_score = 0
    frame = 0
    game_over = False

    obstacles = []
    coin_items = []

    def reset():
        nonlocal current_lane, runner_x, jump_z, jump_vel, slide_timer
        nonlocal speed, road_offset, score, coins, frame, game_over, obstacles, coin_items
        current_lane = 1
        runner_x = float(LANE_CENTERS[current_lane])
        jump_z = 0.0
        jump_vel = 0.0
        slide_timer = 0
        speed = 6.5
        road_offset = 0.0
        score = 0
        coins = 0
        frame = 0
        game_over = False
        obstacles = []
        coin_items = []

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if game_over:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r):
                        reset()
                else:
                    if event.key in (pygame.K_LEFT, pygame.K_a):
                        current_lane = max(0, current_lane - 1)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        current_lane = min(NUM_LANES - 1, current_lane + 1)
                    elif event.key in (pygame.K_UP, pygame.K_w, pygame.K_SPACE):
                        if jump_z <= 0.1 and slide_timer == 0:
                            jump_vel = 12.5
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        if jump_z <= 0.1 and slide_timer == 0:
                            slide_timer = 32

        if not game_over:
            frame += 1
            speed = min(13.5, 6.5 + score / 1600.0)
            road_offset += speed

            # Smooth lateral lane interpolation
            target_x = float(LANE_CENTERS[current_lane])
            runner_x += (target_x - runner_x) * 0.28

            # Jump physics
            if jump_z > 0.0 or jump_vel > 0.0:
                jump_z += jump_vel
                jump_vel -= 0.72
                if jump_z <= 0.0:
                    jump_z = 0.0
                    jump_vel = 0.0

            # Slide timer
            if slide_timer > 0:
                slide_timer -= 1

            # Spawn obstacles & coin lines
            spawn_gap = max(48, 82 - int(score / 250))
            if frame % spawn_gap == 0:
                lane = random.randrange(NUM_LANES)
                kind = random.choice(["barrier", "arch", "pillar"])
                obstacles.append({"lane": lane, "y": -40.0, "kind": kind})

                # Spawn a coin in an open lane
                open_lanes = [l for l in range(NUM_LANES) if l != lane]
                coin_lane = random.choice(open_lanes)
                for c_idx in range(3):
                    coin_items.append({"lane": coin_lane, "y": -40.0 - c_idx * 34})

            # Update coins
            for c in coin_items[:]:
                c["y"] += speed
                cx = LANE_CENTERS[c["lane"]]
                if abs(runner_x - cx) < 26 and abs(runner_y - c["y"]) < 26:
                    coins += 1
                    score += 50
                    coin_items.remove(c)
                elif c["y"] > HEIGHT + 40:
                    coin_items.remove(c)

            # Update obstacles & check collisions
            sliding = slide_timer > 0
            for obs in obstacles[:]:
                obs["y"] += speed
                ox = LANE_CENTERS[obs["lane"]]
                same_lane = abs(runner_x - ox) < 24
                near_runner = abs(runner_y - obs["y"]) < 22

                if same_lane and near_runner:
                    hit = False
                    if obs["kind"] == "barrier" and jump_z < 22:
                        hit = True
                    elif obs["kind"] == "arch" and not sliding:
                        hit = True
                    elif obs["kind"] == "pillar":
                        hit = True

                    if hit:
                        game_over = True
                        best_score = max(best_score, score)

                if obs["y"] > HEIGHT + 50:
                    obstacles.remove(obs)
                    score += 15

            if frame % 4 == 0:
                score += 1

        # Draw Scene
        draw_temple_track(screen, road_offset)

        for c in coin_items:
            cx = LANE_CENTERS[c["lane"]]
            cy = int(c["y"])
            pygame.draw.circle(surface=screen, color=GOLD, center=(cx, cy), radius=11)
            pygame.draw.circle(surface=screen, color=GOLD_DARK, center=(cx, cy), radius=11, width=2)

        for obs in obstacles:
            draw_obstacle(screen, obs)

        draw_runner(
            screen,
            int(runner_x),
            runner_y,
            jump_z,
            slide_timer > 0,
            (frame * 14) % 360,
        )

        # HUD
        pygame.draw.rect(screen, DARK_PANEL, (12, 12, WIDTH - 24, 52), border_radius=12)
        s_surf = font_hud.render(f"SCORE: {score}", True, WHITE)
        c_surf = font_hud.render(f"COINS: {coins}", True, GOLD)
        sp_surf = font_hud.render(f"{int(speed * 10)} KM/H", True, CYAN)
        screen.blit(s_surf, (24, 25))
        screen.blit(c_surf, (175, 25))
        screen.blit(sp_surf, (335, 25))

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((7, 11, 20, 210))
            screen.blit(overlay, (0, 0))

            t1 = font_title.render("RUN ENDED!", True, CRIMSON)
            t2 = font_hud.render(f"Score: {score}  |  Coins: {coins}", True, WHITE)
            t3 = font_hud.render(f"Best Score: {best_score}", True, GOLD)
            t4 = font_small.render("Press SPACE or ENTER to Run Again", True, CYAN)
            screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, HEIGHT // 2 - 85))
            screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, HEIGHT // 2 - 25))
            screen.blit(t3, (WIDTH // 2 - t3.get_width() // 2, HEIGHT // 2 + 12))
            screen.blit(t4, (WIDTH // 2 - t4.get_width() // 2, HEIGHT // 2 + 52))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
