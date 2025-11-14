import pygame
import sys
import random
import math

# -----------------------------
# Basic setup and constants
# -----------------------------
pygame.init()

WIDTH, HEIGHT = 900, 600
WINDOW = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hangman - Pygame Vibe Coding")

FPS = 60
CLOCK = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (180, 180, 180)
DARK_GRAY = (60, 60, 60)
RED = (220, 60, 60)
GREEN = (50, 180, 80)
BLUE = (60, 120, 220)

YELLOW = (240, 210, 70)

# Wordle-style colors
WORDLE_GREEN = (83, 141, 78)
WORDLE_YELLOW = (181, 159, 59)
WORDLE_GRAY = (58, 58, 60)

# Fonts (refreshed)
TITLE_FONT = pygame.font.SysFont("freesansbold", 64)
BIG_FONT = pygame.font.SysFont("freesansbold", 40)
MED_FONT = pygame.font.SysFont("freesansbold", 28)
SMALL_FONT = pygame.font.SysFont("freesansbold", 20)

# Game states
STATE_TITLE = "TITLE"
STATE_PLAYING = "PLAYING"
STATE_GAME_OVER = "GAME_OVER"
STATE_WORDLE = "WORDLE"

# -----------------------------
# Word lists for each difficulty
# All words are uppercase.
# -----------------------------
EASY_WORDS = [
    "APPLE", "TABLE", "CHAIR", "PIZZA", "HOUSE",
    "MOUSE", "WATER", "PLANT", "PHONE", "SMILE",
    "CLOUD", "MUSIC", "CANDY", "BREAD", "LIGHT",
    "HEART", "GRASS", "BERRY", "STONE", "HONEY"
]

NORMAL_WORDS = [
    "ORANGE", "WINDOW", "PLANET", "BRIDGE", "POCKET",
    "GARDEN", "ANIMAL", "BUTTON", "PEOPLE", "SILVER",
    "FOLDER", "MARKET", "JOURNEY", "CIRCLE", "STREAM",
    "LASERS", "NUMBER", "SCHOOL", "TRAVEL", "CENTER"
]

HARD_WORDS = [
    "TRIANGLE", "MYSTICAL", "FRAGMENT", "NOTEBOOK",
    "ELEPHANT", "AVALANCHE", "HORIZONS", "HARMONIC",
    "WHISPERED", "LABYRINTH", "MOONLIGHT", "FIREFLIES",
    "DIAGRAMS", "TANGENTIAL", "SAPPHIRE", "CATACLYSM",
    "GALACTICS", "GEARSHIFT", "SNOWFLAKE", "PLAYWRIGHT"
]


SUPER_HARD_WORDS = [
    "EXTRAORDINARY", "PHOTOSPHERE", "CONSEQUENTLY",
    "MISUNDERSTOOD", "INTERGALACTIC", "HYPERDYNAMIC",
    "CONFIGURATION", "AUTHENTICALLY", "UNCHARITABLE",
    "INCOMPREHENSIBLE", "MULTIDIMENSIONAL", "REVOLUTIONARY",
    "HYPERSENSITIVE", "TRANSFORMATION", "DISPROPORTIONATE",
    "MISCALCULATION", "NEUROTRANSMITTER", "PSYCHOTHERAPIST",
    "ELECTROMAGNETIC", "UNCONSTITUTIONAL"
]

# Simple Wordle-style 5-letter word list for the second-chance game
WORDLE_WORDS = [
    "APPLE", "SOLAR", "EARTH", "NIGHT", "LIGHT",
    "SOUND", "BRAVE", "CRANE", "GHOST", "PLANT",
    "MONEY", "SMILE", "WATER", "STONE", "CLOUD",
    "MUSIC", "STARS", "PARTY", "SWEET", "GAMES"
]

# Difficulty configuration:
# max_wrong controls how many incorrect guesses are allowed
DIFFICULTIES = {
    "EASY": {
        "words": EASY_WORDS,
        "max_wrong": 10,
        "color": GREEN
    },
    "NORMAL": {
        "words": NORMAL_WORDS,
        "max_wrong": 8,
        "color": BLUE
    },
    "HARD": {
        "words": HARD_WORDS,
        "max_wrong": 8,
        "color": YELLOW
    },
    "SUPER HARD": {
        "words": SUPER_HARD_WORDS,
        "max_wrong": 6,
        "color": RED
    }
}

# Keyboard layout (QWERTY style)
KEYBOARD_LAYOUT = [
    "QWERTYUIOP",
    "ASDFGHJKL",
    "ZXCVBNM"
]


# -----------------------------
# Helper classes / structures
# -----------------------------
class Button:
    """Enhanced rectangle button with hover effect used for keyboard and menus."""

    def __init__(self, rect, label, font, bg_color=GRAY, text_color=BLACK):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.font = font
        self.base_color = bg_color
        self.text_color = text_color
        self.active = True  # for keyboard buttons

    def draw(self, surface):
        # Hover effect
        mouse_pos = pygame.mouse.get_pos()
        hovered = self.rect.collidepoint(mouse_pos) and self.active

        # Determine color based on label state (for keyboard keys)
        color = self.base_color
        try:
            # keyboard coloring: correct => WORDLE_GREEN, wrong => RED, inactive => DARK_GRAY
            if self.label and len(self.label) == 1:
                if self.label in correct_letters:
                    color = WORDLE_GREEN
                elif self.label in guessed_letters:
                    color = RED
                else:
                    color = self.base_color
        except Exception:
            color = self.base_color

        if not self.active:
            color = DARK_GRAY

        # Slight lighten on hover
        if hovered:
            color = tuple(min(255, int(c * 1.08)) for c in color)

        # Draw shadow
        shadow_rect = self.rect.move(3, 3)
        pygame.draw.rect(surface, (0, 0, 0, 40), shadow_rect, border_radius=8)

        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, BLACK, self.rect, 2, border_radius=8)

        text_surf = self.font.render(self.label, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        return self.active and self.rect.collidepoint(pos)


# -----------------------------
# Game state variables
# -----------------------------
game_state = STATE_TITLE
current_difficulty = None
secret_word = ""
guessed_letters = set()
correct_letters = set()
wrong_guesses = 0
max_wrong_allowed = 0
keyboard_buttons = []
game_message = ""  # "You Win!" or "Game Over"
won_game = False

# Wordle second-chance state
used_wordle_bonus = False
wordle_solution = ""
wordle_guesses = []  # list of 5-letter strings
wordle_current_guess = ""

# Animation / particles
particles = []  # list of Particle instances
tile_scales = []  # per-letter scale for reveal animation


# -----------------------------
# Game setup helpers
# -----------------------------
def choose_word_for_difficulty(diff_name):
    """Randomly pick a word for the given difficulty."""
    words = DIFFICULTIES[diff_name]["words"]
    return random.choice(words)


def build_keyboard():
    """Create on-screen keyboard buttons arranged in three rows."""
    buttons = []
    # Keyboard region: bottom ~1/3 of the screen
    start_y = 380
    key_width = 50
    key_height = 50
    padding_x = 10
    padding_y = 10

    # Center layout horizontally
    total_width_top_row = len(KEYBOARD_LAYOUT[0]) * (key_width + padding_x) - padding_x
    start_x_top = (WIDTH - total_width_top_row) // 2

    for row_index, row in enumerate(KEYBOARD_LAYOUT):
        y = start_y + row_index * (key_height + padding_y)
        # For each row, we might offset slightly to look nice
        row_length = len(row)
        row_total_width = row_length * (key_width + padding_x) - padding_x
        start_x = (WIDTH - row_total_width) // 2

        for i, letter in enumerate(row):
            x = start_x + i * (key_width + padding_x)
            rect = (x, y, key_width, key_height)
            btn = Button(rect, letter, SMALL_FONT)
            buttons.append(btn)

    return buttons


def start_game(diff_name):
    """Initialize state for a new game with the given difficulty."""
    global game_state, current_difficulty, secret_word
    global guessed_letters, correct_letters, wrong_guesses
    global max_wrong_allowed, keyboard_buttons, game_message, won_game
    global used_wordle_bonus, wordle_solution, wordle_guesses, wordle_current_guess

    current_difficulty = diff_name
    secret_word = choose_word_for_difficulty(diff_name)
    guessed_letters = set()
    correct_letters = set()
    wrong_guesses = 0
    max_wrong_allowed = DIFFICULTIES[diff_name]["max_wrong"]
    keyboard_buttons = build_keyboard()
    game_message = ""
    won_game = False
    # Reset Wordle state
    used_wordle_bonus = False
    wordle_solution = ""
    wordle_guesses = []
    wordle_current_guess = ""
    game_state = STATE_PLAYING
    # initialize tile scales
    global tile_scales, particles
    tile_scales = [1.0 for _ in secret_word]
    particles = []


def go_to_title():
    """Return to the title screen."""
    global game_state, current_difficulty, secret_word
    global guessed_letters, correct_letters, wrong_guesses
    global keyboard_buttons, game_message, won_game
    global used_wordle_bonus, wordle_solution, wordle_guesses, wordle_current_guess

    game_state = STATE_TITLE
    current_difficulty = None
    secret_word = ""
    guessed_letters = set()
    correct_letters = set()
    wrong_guesses = 0
    keyboard_buttons = []
    game_message = ""
    won_game = False
    # Reset Wordle state
    used_wordle_bonus = False
    wordle_solution = ""
    wordle_guesses = []
    wordle_current_guess = ""
    # reset animations
    global tile_scales, particles
    tile_scales = []
    particles = []


# -----------------------------
# Drawing helpers
# -----------------------------
def draw_background(surface):
    """Draw a subtle vertical gradient background."""
    top_color = (245, 247, 250)
    bottom_color = (220, 230, 240)
    for i in range(HEIGHT):
        t = i / HEIGHT
        r = int(top_color[0] * (1 - t) + bottom_color[0] * t)
        g = int(top_color[1] * (1 - t) + bottom_color[1] * t)
        b = int(top_color[2] * (1 - t) + bottom_color[2] * t)
        pygame.draw.line(surface, (r, g, b), (0, i), (WIDTH, i))

def draw_status_bar():
    """Draw the top status bar with difficulty, remaining guesses, and message."""
    # Top bar background
    pygame.draw.rect(WINDOW, DARK_GRAY, (0, 0, WIDTH, 60))
    pygame.draw.line(WINDOW, BLACK, (0, 60), (WIDTH, 60), 2)

    if current_difficulty:
        diff_text = f"Difficulty: {current_difficulty}"
    else:
        diff_text = "Difficulty: -"

    remaining = max_wrong_allowed - wrong_guesses if current_difficulty else 0
    rem_text = f"Remaining guesses: {remaining}" if current_difficulty else ""

    # Left side: difficulty
    diff_surf = MED_FONT.render(diff_text, True, WHITE)
    WINDOW.blit(diff_surf, (20, 18))

    # Center: message
    msg = game_message
    msg_color = GREEN if won_game else RED
    if msg:
        msg_surf = MED_FONT.render(msg, True, msg_color)
        msg_rect = msg_surf.get_rect(center=(WIDTH // 2, 30))
        WINDOW.blit(msg_surf, msg_rect)

    # Right side: remaining guesses
    rem_surf = MED_FONT.render(rem_text, True, WHITE)
    rem_rect = rem_surf.get_rect(right=WIDTH - 20, centery=30)
    WINDOW.blit(rem_surf, rem_rect)

    # Progress bar showing wrong guesses (below the status line)
    if current_difficulty:
        bar_w = 220
        bar_h = 12
        bar_x = WIDTH - bar_w - 20
        bar_y = 60 - bar_h - 8
        pygame.draw.rect(WINDOW, (50, 50, 50), (bar_x, bar_y, bar_w, bar_h), border_radius=6)
        if max_wrong_allowed > 0:
            frac = min(1.0, wrong_guesses / max_wrong_allowed)
        else:
            frac = 0
        fill_w = int(bar_w * frac)
        pygame.draw.rect(WINDOW, RED if frac > 0.6 else YELLOW, (bar_x, bar_y, fill_w, bar_h), border_radius=6)
        # small label
        p_surf = SMALL_FONT.render(f"{wrong_guesses}/{max_wrong_allowed}", True, WHITE)
        p_rect = p_surf.get_rect(right=bar_x - 8, centery=bar_y + bar_h // 2)
        WINDOW.blit(p_surf, p_rect)


def draw_word_area():
    """Draw the masked word (underscores or revealed letters) on the right half."""
    # Draw word as boxed tiles for better visuals
    x_start = 480
    y_base = 180
    tile_w = 58
    tile_h = 78
    spacing = 12

    word_len = len(secret_word)
    total_w = word_len * tile_w + (word_len - 1) * spacing
    x0 = x_start + ((WIDTH - x_start) - total_w) // 2

    for i, ch in enumerate(secret_word):
        x = x0 + i * (tile_w + spacing)
        # scale handling
        scale = 1.0
        if i < len(tile_scales):
            scale = tile_scales[i]

        scaled_w = max(8, int(tile_w * scale))
        scaled_h = max(12, int(tile_h * scale))

        cx = x + tile_w // 2
        cy = y_base + tile_h // 2
        rect = pygame.Rect(cx - scaled_w // 2, cy - scaled_h // 2, scaled_w, scaled_h)

        # Determine tile color
        if game_state == STATE_PLAYING:
            revealed = ch in correct_letters
        else:
            revealed = True

        bg = WHITE if revealed else (245, 245, 245)
        border_col = WORDLE_GREEN if ch in correct_letters else BLACK

        pygame.draw.rect(WINDOW, bg, rect, border_radius=8)
        pygame.draw.rect(WINDOW, border_col, rect, 3, border_radius=8)

        if revealed:
            letter_surf = BIG_FONT.render(ch, True, BLACK)
            WINDOW.blit(letter_surf, letter_surf.get_rect(center=rect.center))

    # Optional: show wrong letters as a row under the tiles
    wrong_only = sorted(list(guessed_letters - correct_letters))
    if wrong_only:
        wrong_text = "Wrong: " + " ".join(wrong_only)
        wrong_surf = SMALL_FONT.render(wrong_text, True, RED)
        wrong_rect = wrong_surf.get_rect(center=(x_start + (WIDTH - x_start) // 2, y_base + tile_h + 28))
        WINDOW.blit(wrong_surf, wrong_rect)


def draw_gallows():
    """Draw the gallows (static structure) on the left half."""
    # Base coordinates for hangman stand (left side)
    base_x = 120
    base_y = HEIGHT - 80

    # Base
    pygame.draw.line(WINDOW, BLACK, (40, base_y), (200, base_y), 6)
    # Vertical post
    pygame.draw.line(WINDOW, BLACK, (120, base_y), (120, 150), 6)
    # Top beam
    pygame.draw.line(WINDOW, BLACK, (120, 150), (260, 150), 6)
    # Rope
    pygame.draw.line(WINDOW, BLACK, (260, 150), (260, 190), 4)


class Particle:
    """Simple particle for small burst effects."""

    def __init__(self, pos, vel, life, color, size=4):
        self.x, self.y = pos
        self.vx, self.vy = vel
        self.life = life
        self.max_life = life
        self.color = color
        self.size = size

    def update(self, dt):
        # simple physics + fade
        self.vy += 200 * dt  # gravity
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, int(255 * (self.life / self.max_life)))
        col = (self.color[0], self.color[1], self.color[2], alpha)
        # Pygame doesn't support per-primitive alpha easily, draw a circle with no alpha
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), max(1, int(self.size)))


def spawn_particles(pos, color, count=18):
    """Spawn a burst of particles at pos with given color."""
    global particles
    for i in range(count):
        angle = random.uniform(0, 2 * 3.14159)
        speed = random.uniform(40, 260)
        vx = speed * random.uniform(0.2, 1.0) * math.cos(angle) if 'math' in globals() else speed * random.uniform(0.2, 1.0) * 1
        vy = speed * random.uniform(-1.0, 0.2) * math.sin(angle) if 'math' in globals() else speed * random.uniform(-1.0, 0.2) * 1
        # fallback simple velocity if math not imported
        if 'math' in globals():
            vx = speed * math.cos(angle)
            vy = speed * math.sin(angle)
        else:
            vx = random.uniform(-speed, speed)
            vy = random.uniform(-speed, speed)
        p = Particle(pos, (vx, vy), life=random.uniform(0.5, 1.0), color=color, size=random.uniform(2, 5))
        particles.append(p)


def update_animations(dt):
    """Advance particles and tile reveal scales."""
    global particles, tile_scales
    # Update particles
    new_particles = []
    for p in particles:
        p.update(dt)
        if p.life > 0:
            new_particles.append(p)
    particles = new_particles

    # Update tile scales towards 1.0
    for i in range(len(tile_scales)):
        s = tile_scales[i]
        if s < 0.99:
            # ease out growth
            s += dt * 6.0
            if s > 1.0:
                s = 1.0
            tile_scales[i] = s


def draw_hangman_parts():
    """
    Draw the hangman body parts based on wrong_guesses and
    difficulty rules.

    For Easy: up to 10 stages including decorative details (eyes, mouth, nose, etc).
    For Normal/Hard: first 8 stages.
    For Super Hard: 6 stages (head, body, left leg, right leg, left arm, right arm).
    """
    # Determine how many total parts are used for this difficulty
    if current_difficulty == "EASY":
        total_parts = 10
    elif current_difficulty in ("NORMAL", "HARD"):
        total_parts = 8
    else:  # SUPER HARD
        total_parts = 6

    # Limit the number of parts drawn to wrong_guesses
    parts_to_draw = min(wrong_guesses, total_parts)

    # Coordinates for the stick figure
    head_center = (260, 220)
    head_radius = 30
    body_start = (260, 250)
    body_end = (260, 330)
    arm_left_end = (220, 280)
    arm_right_end = (300, 280)
    leg_left_end = (230, 380)
    leg_right_end = (290, 380)

    # drawing order (10 max)
    # 0: head
    # 1: body
    # 2: left arm
    # 3: right arm
    # 4: left leg
    # 5: right leg
    # 6: left eye (easy/normal/hard)
    # 7: right eye (easy/normal/hard)
    # 8: mouth (easy only)
    # 9: nose / beard-ish (easy only)
    if parts_to_draw >= 1:
        # Head
        pygame.draw.circle(WINDOW, BLACK, head_center, head_radius, 3)
    if parts_to_draw >= 2:
        # Body
        pygame.draw.line(WINDOW, BLACK, body_start, body_end, 4)
    if parts_to_draw >= 3:
        # Left arm
        pygame.draw.line(WINDOW, BLACK, (260, 275), arm_left_end, 4)
    if parts_to_draw >= 4:
        # Right arm
        pygame.draw.line(WINDOW, BLACK, (260, 275), arm_right_end, 4)
    if parts_to_draw >= 5:
        # Left leg
        pygame.draw.line(WINDOW, BLACK, body_end, leg_left_end, 4)
    if parts_to_draw >= 6:
        # Right leg
        pygame.draw.line(WINDOW, BLACK, body_end, leg_right_end, 4)

    # For difficulties with 8-10 parts, add facial details
    if current_difficulty in ("EASY", "NORMAL", "HARD"):
        if parts_to_draw >= 7 and total_parts >= 8:
            # Left eye
            pygame.draw.circle(WINDOW, BLACK, (250, 210), 3)
        if parts_to_draw >= 8 and total_parts >= 8:
            # Right eye
            pygame.draw.circle(WINDOW, BLACK, (270, 210), 3)
    if current_difficulty == "EASY":
        if parts_to_draw >= 9:
            # Mouth
            pygame.draw.arc(
                WINDOW, BLACK, (248, 220, 24, 14), 3.14, 0, 2
            )
        if parts_to_draw >= 10:
            # Nose / decorative line (could be beard-ish)
            pygame.draw.line(WINDOW, BLACK, (260, 215), (260, 225), 2)


def draw_keyboard():
    """Draw the on-screen keyboard buttons."""
    for btn in keyboard_buttons:
        btn.draw(WINDOW)


def draw_title_screen():
    """Draw the title screen where the user picks difficulty."""
    draw_background(WINDOW)

    # Title with slight shadow
    shadow = TITLE_FONT.render("HANGMAN", True, (50, 50, 50))
    shadow_rect = shadow.get_rect(center=(WIDTH // 2 + 4, 134))
    WINDOW.blit(shadow, shadow_rect)

    title_surf = TITLE_FONT.render("HANGMAN", True, BLACK)
    title_rect = title_surf.get_rect(center=(WIDTH // 2, 130))
    WINDOW.blit(title_surf, title_rect)

    subtitle_surf = MED_FONT.render(
        "Click a difficulty to start", True, DARK_GRAY
    )
    subtitle_rect = subtitle_surf.get_rect(center=(WIDTH // 2, 190))
    WINDOW.blit(subtitle_surf, subtitle_rect)

    # Difficulty buttons
    diff_names = list(DIFFICULTIES.keys())
    buttons = []
    btn_width = 260
    btn_height = 60
    spacing = 20
    total_height = len(diff_names) * (btn_height + spacing) - spacing
    start_y = (HEIGHT - total_height) // 2 + 40

    for i, name in enumerate(diff_names):
        x = (WIDTH - btn_width) // 2
        y = start_y + i * (btn_height + spacing)
        rect = (x, y, btn_width, btn_height)
        color = DIFFICULTIES[name]["color"]
        btn = Button(rect, name, MED_FONT, bg_color=color, text_color=BLACK)
        buttons.append(btn)
        btn.draw(WINDOW)

    return buttons  # Return these so we can handle clicks


def draw_game_screen():
    """Draw the main game screen (status, gallows, word, keyboard)."""
    draw_background(WINDOW)

    # Status bar on top
    draw_status_bar()

    # Left side: gallows + hangman
    draw_gallows()
    draw_hangman_parts()

    # Right side: word area
    draw_word_area()

    # Bottom: keyboard
    draw_keyboard()

    # Draw particles on top
    for p in particles:
        p.draw(WINDOW)

    # Instructions after game over
    if game_state == STATE_GAME_OVER:
        info_text = "Click anywhere to return to title"
        info_surf = SMALL_FONT.render(info_text, True, DARK_GRAY)
        info_rect = info_surf.get_rect(center=(WIDTH // 2, HEIGHT - 40))
        WINDOW.blit(info_surf, info_rect)

        # Draw a subtle 'Return' button to make it clear
        ret_rect = (WIDTH // 2 - 110, HEIGHT - 86, 220, 40)
        ret_btn = Button(ret_rect, "Return to Title", SMALL_FONT, bg_color=GRAY)
        ret_btn.draw(WINDOW)


# -----------------------------
# Game logic helpers
# -----------------------------
def handle_letter_guess(letter):
    """
    Apply a guessed letter to the game state:
    - mark keyboard button inactive
    - update correct/wrong guesses
    - update game_state if win/lose
    """
    global wrong_guesses, game_state, game_message, won_game, used_wordle_bonus

    letter = letter.upper()

    # If already guessed, ignore
    if letter in guessed_letters:
        return

    guessed_letters.add(letter)

    if letter in secret_word:
        # Correct guess: reveal all occurrences
        correct_letters.add(letter)

        # Trigger tile scale animations and particles for each matching letter
        try:
            for i, ch in enumerate(secret_word):
                if ch == letter:
                    if i < len(tile_scales):
                        tile_scales[i] = 0.18
                    # spawn green burst at tile location
                    # compute tile center roughly
                    x_start = 480
                    tile_w = 58
                    spacing = 12
                    total_w = len(secret_word) * tile_w + (len(secret_word) - 1) * spacing
                    x0 = x_start + ((WIDTH - x_start) - total_w) // 2
                    tx = x0 + i * (tile_w + spacing) + tile_w // 2
                    ty = 180 + tile_w // 2
                    spawn_particles((tx, ty), WORDLE_GREEN)
        except Exception:
            pass

        # Check if we've revealed all letters (win condition)
        all_revealed = all(ch in correct_letters for ch in secret_word)
        if all_revealed:
            game_state = STATE_GAME_OVER
            game_message = "You Win!"
            won_game = True
    else:
        # Wrong guess: increment wrong_guesses and draw more hangman parts
        wrong_guesses += 1

        # Lose if we've used up all allowed wrong guesses
        if wrong_guesses >= max_wrong_allowed:
            # If we haven't used the Wordle bonus yet, start the Wordle second-chance mini-game
            if not used_wordle_bonus:
                start_wordle_second_chance()
            else:
                game_state = STATE_GAME_OVER
                game_message = "Game Over"
                won_game = False
        else:
            # spawn a small red burst near the gallows head to emphasize the mistake
            spawn_particles((260, 220), RED)


def handle_keyboard_click(pos):
    """
    Check if the player clicked on a keyboard button and
    process the letter guess.
    """
    if game_state != STATE_PLAYING:
        return

    for btn in keyboard_buttons:
        if btn.is_clicked(pos):
            btn.active = False  # Disable this key
            handle_letter_guess(btn.label)
            break


# -----------------------------
# Wordle second-chance helpers
# -----------------------------
def start_wordle_second_chance():
    """
    Start the Wordle-style second-chance game.
    If the player solves the Wordle, they gain +3 extra wrong guesses
    and the hangman game resumes. If they fail all attempts, the loss stands.
    """
    global game_state, wordle_solution, wordle_guesses, wordle_current_guess
    global game_message

    game_state = STATE_WORDLE
    wordle_solution = random.choice(WORDLE_WORDS)
    wordle_guesses = []
    wordle_current_guess = ""
    game_message = "Second chance: solve Wordle for +3 guesses"

def get_wordle_colors(guess, solution):
    """
    Return a list of 5 colors (WORDLE_GREEN / WORDLE_YELLOW / WORDLE_GRAY)
    describing how each letter in the guess matches the solution.
    """
    # Make everything uppercase to be safe
    guess = guess.upper()
    solution = solution.upper()

    colors = [WORDLE_GRAY] * 5

    # First pass: mark greens and track remaining letters in solution
    remaining = {}
    for i in range(5):
        s_ch = solution[i]
        g_ch = guess[i]
        if g_ch == s_ch:
            colors[i] = WORDLE_GREEN
        else:
            remaining[s_ch] = remaining.get(s_ch, 0) + 1

    # Second pass: mark yellows where applicable
    for i in range(5):
        if colors[i] == WORDLE_GREEN:
            continue
        g_ch = guess[i]
        if remaining.get(g_ch, 0) > 0:
            colors[i] = WORDLE_YELLOW
            remaining[g_ch] -= 1

    return colors

def draw_wordle_screen():
    """Draw the Wordle-style second-chance screen."""
    draw_background(WINDOW)

    # Reuse the status bar to still show difficulty and remaining guesses
    draw_status_bar()

    # Title for the second-chance game
    title_surf = BIG_FONT.render("Wordle Second Chance", True, BLACK)
    title_rect = title_surf.get_rect(center=(WIDTH // 2, 110))
    WINDOW.blit(title_surf, title_rect)

    info_surf = SMALL_FONT.render(
        "Type a 5-letter word, ENTER to submit, BACKSPACE to erase.", True, DARK_GRAY
    )
    info_rect = info_surf.get_rect(center=(WIDTH // 2, 150))
    WINDOW.blit(info_surf, info_rect)

    # Draw a 6x5 grid (6 guesses, 5 letters)
    rows = 6
    cols = 5
    cell_size = 60
    padding = 10
    grid_width = cols * cell_size + (cols - 1) * padding
    grid_height = rows * cell_size + (rows - 1) * padding

    # vertically center the grid (avoid going offscreen)
    start_x = (WIDTH - grid_width) // 2
    start_y = max(120, (HEIGHT - grid_height) // 2)

    # Draw each cell
    for row in range(rows):
        for col in range(cols):
            x = start_x + col * (cell_size + padding)
            y = start_y + row * (cell_size + padding)
            rect = pygame.Rect(x, y, cell_size, cell_size)

            bg_color = WHITE
            border_color = BLACK
            letter_to_draw = ""

            if row < len(wordle_guesses):
                # Completed guess row: color tiles based on feedback
                guess = wordle_guesses[row]
                colors = get_wordle_colors(guess, wordle_solution)
                bg_color = colors[col]
                letter_to_draw = guess[col]
            elif row == len(wordle_guesses):
                # Current row being typed
                if col < len(wordle_current_guess):
                    letter_to_draw = wordle_current_guess[col]

            pygame.draw.rect(WINDOW, bg_color, rect, border_radius=4)
            pygame.draw.rect(WINDOW, border_color, rect, 2, border_radius=4)

            if letter_to_draw:
                letter_surf = BIG_FONT.render(letter_to_draw, True, BLACK)
                letter_rect = letter_surf.get_rect(center=rect.center)
                WINDOW.blit(letter_surf, letter_rect)

    # Draw an on-screen keyboard for Wordle under the grid
    # Compute letter colors based on previous guesses (best color wins: green > yellow > gray)
    letter_colors = {chr(c): WORDLE_GRAY for c in range(ord('A'), ord('Z')+1)}
    for guess in wordle_guesses:
        colors = get_wordle_colors(guess, wordle_solution)
        for i, ch in enumerate(guess):
            prev = letter_colors.get(ch, WORDLE_GRAY)
            new = colors[i]
            # priority: green > yellow > gray
            if prev == WORDLE_GREEN:
                continue
            if new == WORDLE_GREEN:
                letter_colors[ch] = WORDLE_GREEN
            elif new == WORDLE_YELLOW and prev != WORDLE_YELLOW:
                letter_colors[ch] = WORDLE_YELLOW

    # Keyboard layout drawing
    key_w = 44
    key_h = 44
    key_pad = 8
    kb_start_y = start_y + grid_height + 18
    if kb_start_y + 3 * (key_h + key_pad) > HEIGHT - 20:
        kb_start_y = HEIGHT - (3 * (key_h + key_pad)) - 20

    for row_index, row_keys in enumerate(KEYBOARD_LAYOUT):
        row_len = len(row_keys)
        row_total_w = row_len * (key_w + key_pad) - key_pad
        row_x0 = (WIDTH - row_total_w) // 2
        y = kb_start_y + row_index * (key_h + key_pad)
        for i, ch in enumerate(row_keys):
            x = row_x0 + i * (key_w + key_pad)
            rect = pygame.Rect(x, y, key_w, key_h)
            col = letter_colors.get(ch, WORDLE_GRAY)
            pygame.draw.rect(WINDOW, col, rect, border_radius=6)
            pygame.draw.rect(WINDOW, BLACK, rect, 2, border_radius=6)
            ch_surf = SMALL_FONT.render(ch, True, BLACK)
            WINDOW.blit(ch_surf, ch_surf.get_rect(center=rect.center))

# -----------------------------
# Main game loop
# -----------------------------
def main():
    global game_state

    running = True
    title_buttons = []  # Buttons on title screen (re-built each frame)

    while running:
        dt_ms = CLOCK.tick(FPS)
        dt = dt_ms / 1000.0

        # advance animations
        update_animations(dt)

        if game_state == STATE_TITLE:
            # Draw title screen and build difficulty buttons
            title_buttons = draw_title_screen()
        elif game_state == STATE_WORDLE:
            # Draw the Wordle second-chance screen
            draw_wordle_screen()
        else:
            # Draw main game screen (playing or final game-over)
            draw_game_screen()

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos

                if game_state == STATE_TITLE:
                    # Handle clicks on difficulty buttons
                    for btn in title_buttons:
                        if btn.is_clicked(mouse_pos):
                            start_game(btn.label)
                            break

                elif game_state == STATE_PLAYING:
                    # Handle clicks on keyboard
                    handle_keyboard_click(mouse_pos)

                elif game_state == STATE_GAME_OVER:
                    # Any click returns to title
                    go_to_title()

            elif event.type == pygame.KEYDOWN and game_state == STATE_WORDLE:
                # Handle typing for the Wordle-style second-chance game
                global used_wordle_bonus, max_wrong_allowed, game_message, won_game
                global wordle_current_guess, wordle_guesses

                if pygame.K_a <= event.key <= pygame.K_z:
                    # Add a letter to the current guess (up to 5 letters)
                    if len(wordle_current_guess) < 5:
                        wordle_current_guess += chr(event.key).upper()

                elif event.key == pygame.K_BACKSPACE:
                    # Remove last letter
                    wordle_current_guess = wordle_current_guess[:-1]

                elif event.key == pygame.K_RETURN:
                    # Submit guess if it's 5 letters
                    if len(wordle_current_guess) == 5:
                        guess = wordle_current_guess.upper()
                        wordle_guesses.append(guess)
                        wordle_current_guess = ""

                        # Check for Wordle success
                        if guess == wordle_solution:
                            # Player earns +3 extra wrong guesses and returns to Hangman
                            max_wrong_allowed += 3
                            used_wordle_bonus = True
                            game_message = "Wordle success! +3 guesses"
                            won_game = False  # Still in hangman, just with extra chances
                            game_state = STATE_PLAYING
                        else:
                            # If we've used all 6 Wordle attempts and still failed,
                            # the original hangman loss stands.
                            if len(wordle_guesses) >= 6:
                                game_state = STATE_GAME_OVER
                                game_message = "Game Over"
                                won_game = False


if __name__ == "__main__":
    print("Launching hangman_pygame.py ...")  # DEBUG

    try:
        main()
    except Exception as e:
        print("ERROR in game:", e)
        import traceback
        traceback.print_exc()