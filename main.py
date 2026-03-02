import pygame
import numpy as np
import math
from settings import *
from world import get_walls_food
from gamestate import GameState
from pacman import Pacman
from ghost import Ghost
from alpha_beta import get_best_action

pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("🎮 Pacman Game")
clock = pygame.time.Clock()

# Fonts
title_font = pygame.font.Font(None, 60)
font = pygame.font.Font(None, 28)
big_font = pygame.font.Font(None, 72)
small_font = pygame.font.Font(None, 20)

# aam thanh
def create_sound(frequency, duration_ms, amplitude=0.3):
    """Create a sine wave sound"""
    sample_rate = 22050
    frames = int(sample_rate * duration_ms / 1000)
    t = np.linspace(0, duration_ms/1000, frames, False)
    wave = amplitude * np.sin(2 * np.pi * frequency * t)
    wave_int16 = np.int16(wave * 32767)
    sound = pygame.sndarray.make_sound(wave_int16)
    return sound

try:
    eat_sound = create_sound(800, 50)
    die_sound = create_sound(200, 300)
    win_sound = create_sound(600, 100)
except:
    eat_sound = die_sound = win_sound = None

# Button class
class Button:
    def __init__(self, x, y, width, height, text, color=(100, 100, 200), text_color=(255, 255, 255)):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.text_color = text_color
        self.hover = False
    
    def draw(self, surface):
        color = tuple(min(c + 50, 255) for c in self.color) if self.hover else self.color
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, (200, 200, 255), self.rect, 3)
        
        text_surf = font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)
    
    def update(self, pos):
        self.hover = self.rect.collidepoint(pos)

def reset_game():
    walls, food = get_walls_food()
    pacman = Pacman((1, 1))
    
    ghosts = [
        Ghost((5, 8), "Blinky", (255, 0, 0)),      # Red
        Ghost((5, 10), "Inky", (0, 255, 255))      # Cyan
    ]
    
    state = GameState(pacman, ghosts, food, walls)
    return state, None

# Game states
MENU = 0
PLAYING = 1
GAME_OVER = 2
GAME_WON = 3

# Initialize
state, _ = reset_game()
game_state = MENU
message_time = 0
last_action = None  # Last successful action
next_action = None  # Next desired action (from user input)

# Create buttons
start_btn = Button(SCREEN_WIDTH//2 - 80, 190, 160, 50, "START GAME")
replay_btn = Button(SCREEN_WIDTH//2 - 80, SCREEN_HEIGHT//2, 160, 50, "PLAY AGAIN")

running = True

while running:
    clock.tick(FPS)
    mouse_pos = pygame.mouse.get_pos()
    message_time = max(0, message_time - 1)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if game_state == MENU and start_btn.is_clicked(mouse_pos):
                state, last_action = reset_game()
                game_state = PLAYING
            elif game_state in [GAME_OVER, GAME_WON] and replay_btn.is_clicked(mouse_pos):
                state, last_action = reset_game()
                game_state = PLAYING
        elif event.type == pygame.KEYDOWN and game_state == PLAYING:
            if event.key == pygame.K_RIGHT:
                last_action = (0, 1)
            elif event.key == pygame.K_LEFT:
                last_action = (0, -1)
            elif event.key == pygame.K_DOWN:
                last_action = (1, 0)
            elif event.key == pygame.K_UP:
                last_action = (-1, 0)

    # Update button hover state
    if game_state == MENU:
        start_btn.update(mouse_pos)
    elif game_state in [GAME_OVER, GAME_WON]:
        replay_btn.update(mouse_pos)

    # Game logic
    if game_state == PLAYING:
        if not state.isWin() and not state.isLose():
            # Pacman move - only move if action is valid, otherwise stay in place
            if last_action:
                legal_actions = state.getLegalActions(0)
                if last_action in legal_actions:
                    state = state.generateSuccessor(0, last_action)

            # Ghost AI moves
            for ghost_idx in range(len(state.ghosts)):
                action = get_best_action(state, ghost_idx + 1)
                if action:
                    state = state.generateSuccessor(ghost_idx + 1, action)

            # Play sounds
            if state.ate_food and eat_sound:
                eat_sound.play()

        # Check game state
        if state.isWin():
            game_state = GAME_WON
            if win_sound:
                win_sound.play()
        elif state.isLose():
            game_state = GAME_OVER
            if die_sound:
                die_sound.play()

    # DRAW
    screen.fill((10, 10, 20))

    if game_state == MENU:
        # Main menu centered on screen
        title = title_font.render("PACMAN", True, (255, 255, 0))
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 60))
        screen.blit(title, title_rect)

        subtitle = font.render("Classic Game", True, (200, 200, 200))
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH//2, 130))
        screen.blit(subtitle, subtitle_rect)

        start_btn.draw(screen)

        info1 = small_font.render("Use Arrow Keys (↑ ↓ ← →) to move", True, (150, 150, 150))
        info1_rect = info1.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT - 60))
        screen.blit(info1, info1_rect)
        
        info2 = small_font.render("Eat all pellets to win!", True, (150, 150, 150))
        info2_rect = info2.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT - 35))
        screen.blit(info2, info2_rect)

    else:
        # Game screen
        # Draw walls
        for wall in state.walls:
            pygame.draw.rect(screen, (33, 66, 132),
                             (wall[1]*CELL_SIZE, wall[0]*CELL_SIZE,
                              CELL_SIZE, CELL_SIZE))

        # Draw food
        for f in state.food:
            pygame.draw.circle(screen, (200, 180, 100),
                               (f[1]*CELL_SIZE+CELL_SIZE//2, f[0]*CELL_SIZE+CELL_SIZE//2), 2)

        # Draw Pacman with mouth
        pacman_x = state.pacman.position[1]*CELL_SIZE + CELL_SIZE//2
        pacman_y = state.pacman.position[0]*CELL_SIZE + CELL_SIZE//2
        pygame.draw.circle(screen, (255, 255, 0), (pacman_x, pacman_y), 11)
        # Mouth cutout (wedge pointing right)
        mouth_angle = 50
        mouth_radius = 11
        angle_rad = math.radians(mouth_angle / 2)
        mouth_points = [
            (pacman_x, pacman_y),
            (pacman_x + mouth_radius * math.cos(angle_rad), pacman_y - mouth_radius * math.sin(angle_rad)),
            (pacman_x + mouth_radius * math.cos(-angle_rad), pacman_y + mouth_radius * math.sin(angle_rad))
        ]
        pygame.draw.polygon(screen, (10, 10, 20), mouth_points)

        # Draw Ghosts
        # Group ghosts by position to avoid overlapping
        ghost_positions = {}
        for idx, ghost in enumerate(state.ghosts):
            pos = ghost.position
            if pos not in ghost_positions:
                ghost_positions[pos] = []
            ghost_positions[pos].append((idx, ghost))
        
        # Draw each ghost, with offset if multiple ghosts at same position
        for pos, ghosts_at_pos in ghost_positions.items():
            for order, (idx, ghost) in enumerate(ghosts_at_pos):
                ghost_x = pos[1]*CELL_SIZE + CELL_SIZE//2
                ghost_y = pos[0]*CELL_SIZE + CELL_SIZE//2
                
                # Add offset if multiple ghosts at same position
                if len(ghosts_at_pos) > 1:
                    if order == 0:
                        ghost_x -= 5
                    else:
                        ghost_x += 5
                
                pygame.draw.circle(screen, ghost.color, (ghost_x, ghost_y), 11)
                # Eyes
                pygame.draw.circle(screen, (255, 255, 255), (ghost_x-4, ghost_y-2), 2)
                pygame.draw.circle(screen, (255, 255, 255), (ghost_x+4, ghost_y-2), 2)

        # Draw HUD
        food_text = font.render(f"Pellets: {len(state.food)}", True, (200, 180, 100))
        screen.blit(food_text, (SCREEN_WIDTH - 200, 10))

        score_text = font.render(f"Score: {state.score}", True, (255, 255, 255))
        screen.blit(score_text, (SCREEN_WIDTH - 200, 35))

    if game_state == GAME_WON:
        # Win overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        win_text = big_font.render("YOU WIN!", True, (0, 255, 0))
        win_rect = win_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
        screen.blit(win_text, win_rect)

        score_text = font.render(f"Final Score: {state.score}", True, (255, 255, 255))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 10))
        screen.blit(score_text, score_rect)

        replay_btn.draw(screen)

    elif game_state == GAME_OVER:
        # Game Over overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        over_text = big_font.render("GAME OVER!", True, (255, 0, 0))
        over_rect = over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
        screen.blit(over_text, over_rect)

        score_text = font.render(f"Score: {state.score}", True, (255, 255, 255))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 10))
        screen.blit(score_text, score_rect)

        replay_btn.draw(screen)

    pygame.display.flip()

pygame.quit()