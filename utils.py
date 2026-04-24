import json
import math
import os
import random
import pygame

HERE = os.path.dirname(os.path.abspath(__file__))
WORDSPATH = os.path.join(HERE, 'words.json')
FONTPATH = os.path.join(HERE, 'font.ttf')
SPRITESDIR = os.path.join(HERE, 'sprites')
MUSICPATH = os.path.join(HERE, 'music.ogg')
WIDTH, HEIGHT = 1024, 640
FPS = 60
BGTOP = (22, 24, 38)
BGBOTTOM = (12, 10, 24)
WHITE = (230, 230, 240)
DIM = (140, 140, 160)
GREEN = (80, 220, 120)
RED = (240, 80, 80)
YELLOW = (250, 210, 90)
CYAN = (100, 220, 240)
MAGENTA = (230, 100, 220)
ORANGE = (255, 160, 80)
K = 10
MAXENEMIES = 10
COMBOTIERS = [1.0, 1.5, 2.0, 3.0]
ENEMIES = [
    {'name': 'Goblin', 'color': (120, 180, 80), 'shape': 'blob', 'hp': 55, 'atktime': 10500, 'atkdmg': 12},
    {'name': 'Orc', 'color': (160, 100, 60), 'shape': 'bigblob', 'hp': 80, 'atktime': 9500, 'atkdmg': 15},
    {'name': 'Wraith', 'color': (170, 130, 210), 'shape': 'ghost', 'hp': 100, 'atktime': 8500, 'atkdmg': 18},
    {'name': 'Troll', 'color': (90, 160, 120), 'shape': 'bigblob', 'hp': 130, 'atktime': 8000, 'atkdmg': 20},
    {'name': 'Dark Mage', 'color': (140, 90, 200), 'shape': 'ghost', 'hp': 150, 'atktime': 7500, 'atkdmg': 22},
    {'name': 'Dragon', 'color': (220, 70, 70), 'shape': 'dragon', 'hp': 260, 'atktime': 6500, 'atkdmg': 30}
]
FALLBACKWORDS = {
    'short': ['code', 'fast', 'type', 'win', 'run', 'fire', 'hit', 'zap'],
    'medium': ['python', 'battle', 'dragon', 'castle', 'attack', 'knight'],
    'long': ['keyboard', 'champion', 'legendary', 'adventure']
}

def levenshtein(a, b):
    if len(a) < len(b):
        return levenshtein(b, a)
    if len(b) == 0:
        return len(a)
    previous = list(range(len(b) + 1))
    for i, char_a in enumerate(a):
        current = [i + 1]
        for j, char_b in enumerate(b):
            current.append(min(
                previous[j + 1] + 1,
                current[j] + 1,
                previous[j] + (char_a != char_b)
            ))
        previous = current
    return previous[-1]

def computedamage(word, typed):
    if not word:
        return 0
    base = len(word) * K
    ratio = 1.0 - levenshtein(word, typed) / len(word)
    return max(0, int(round(base * ratio)))

def loadwords():
    try:
        with open(WORDSPATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except:
        return dict(FALLBACKWORDS)
    out = {}
    for key in ['short', 'medium', 'long']:
        words = data.get(key) if isinstance(data, dict) else None
        if isinstance(words, list):
            cleaned = [str(w).strip().lower() for w in words if str(w).strip()]
            out[key] = cleaned or list(FALLBACKWORDS[key])
        else:
            out[key] = list(FALLBACKWORDS[key])
    return out

fonts = {}
sprites = {}

def get_font(size):
    if size in fonts:
        return fonts[size]
    try:
        if os.path.exists(FONTPATH):
            f = pygame.font.Font(FONTPATH, size)
        else:
            f = pygame.font.SysFont('consolas,menlo,dejavusansmono,monospace', size, bold=True)
    except:
        f = pygame.font.Font(None, size)
    fonts[size] = f
    return f

def get_sprite(name):
    if name in sprites:
        return sprites[name]
    for ext in ['', '.png', '.jpg', '.jpeg']:
        path = os.path.join(SPRITESDIR, name + ext)
        if os.path.exists(path):
            try:
                img = pygame.image.load(path).convert_alpha()
                sprites[name] = img
                return img
            except:
                break
    sprites[name] = None
    return None

def draw_text(screen, text, size, color, center=None, topleft=None, topright=None):
    surf = get_font(size).render(text, True, color)
    rect = surf.get_rect()
    if center:
        rect.center = center
    elif topleft:
        rect.topleft = topleft
    elif topright:
        rect.topright = topright
    screen.blit(surf, rect)

random.seed(42)
STARS = []
for i in range(80):
    STARS.append((random.randint(0, WIDTH), random.randint(0, HEIGHT), random.choice([1, 1, 1, 2]), random.random() * math.tau))
random.seed()

def draw_background(screen):
    for y in range(0, HEIGHT, 4):
        t = y / (HEIGHT - 1)
        r = int(BGTOP[0] * (1 - t) + BGBOTTOM[0] * t)
        g = int(BGTOP[1] * (1 - t) + BGBOTTOM[1] * t)
        b = int(BGTOP[2] * (1 - t) + BGBOTTOM[2] * t)
        pygame.draw.rect(screen, (r, g, b), (0, y, WIDTH, 4))
    t = pygame.time.get_ticks() / 800.0
    for sx, sy, ssize, phase in STARS:
        flicker = 0.6 + 0.4 * (0.5 + 0.5 * math.sin(t + phase))
        c = int(200 * flicker)
        pygame.draw.rect(screen, (c, c, c), (sx, sy, ssize, ssize))

def draw_healthbar(screen, x, y, w, h, current, maximum, label=''):
    maximum = max(1, maximum)
    pct = max(0.0, min(1.0, current / maximum))
    pygame.draw.rect(screen, (40, 20, 30), (x, y, w, h), border_radius=6)
    fill = GREEN if pct > 0.5 else YELLOW if pct > 0.25 else RED
    pygame.draw.rect(screen, fill, (x + 2, y + 2, int(w - 4 * pct), h - 4), border_radius=5)
    pygame.draw.rect(screen, WHITE, (x, y, w, h), 2, border_radius=6)
    if label:
        draw_text(screen, label, 14, WHITE, topleft=(x + 6, y + h // 2 - 7))
        draw_text(screen, '{}/{}'.format(int(current), int(maximum)), 14, WHITE, topright=(x + w - 6, y + h // 2 - 7))

def draw_timerbar(screen, x, y, w, h, timeleft, timetotal):
    timetotal = max(1, timetotal)
    pct = max(0.0, min(1.0, timeleft / timetotal))
    pygame.draw.rect(screen, (30, 30, 50), (x, y, w, h), border_radius=4)
    col = CYAN if pct > 0.5 else YELLOW if pct > 0.25 else RED
    pygame.draw.rect(screen, col, (x + 2, y + 2, int((w - 4) * pct), h - 4), border_radius=3)

def draw_highlighted_word(screen, word, typed, size, centerx, y):
    f = get_font(size)
    chars = []
    
    for i, ch in enumerate(word):
        if i < len(typed):
            if typed[i] == ch:
                surf = f.render(ch, True, GREEN)
            else:
                surf = f.render(typed[i], True, RED)
        else:
            surf = f.render(ch, True, WHITE)
        chars.append(surf)

    extras = [f.render(c, True, RED) for c in typed[len(word):]]
    total_width = sum(s.get_width() for s in chars + extras)
    x = centerx - total_width // 2
    caret_x = x

    for i, surf in enumerate(chars):
        if i == len(typed):
            caret_x = x
        screen.blit(surf, (x, y))
        x += surf.get_width()

    if len(typed) >= len(word):
        caret_x = x

    for surf in extras:
        screen.blit(surf, (x, y))
        x += surf.get_width()
    
    if (pygame.time.get_ticks() % 800) < 400:
        height = chars[0].get_height() if chars else f.get_height()
        pygame.draw.rect(screen, CYAN, (caret_x, y, 2, height))

shake_intensity = 0
shake_time = 0
flash_alpha = 0
flash_color = (255, 255, 255)
texts = []

def shake_effects(intensity=10, duration=220):
    global shake_intensity, shake_time
    shake_intensity = max(shake_intensity, intensity)
    shake_time = max(shake_time, duration)

def flash_effects(alpha=110, color=(255, 255, 255)):
    global flash_alpha, flash_color
    flash_alpha = max(flash_alpha, alpha)
    flash_color = color

def add_text_effects(x, y, text, color=YELLOW, big=False):
    global texts
    texts.append({'x': x, 'y': y, 'text': text, 'color': color, 'life': 900, 'max': 900, 'big': big})

def update_effects(dt):
    global shake_time, shake_intensity, flash_alpha, texts
    if shake_time > 0:
        shake_time -= dt
    if shake_time <= 0:
        shake_intensity = 0
    if flash_alpha > 0:
        flash_alpha = max(0, flash_alpha - dt * 0.35)
    texts = [t for t in texts if t['life'] > 0]
    for t in texts:
        t['life'] -= dt
        t['y'] -= dt * 0.05

def get_offset_effects():
    global shake_intensity, shake_time
    if shake_intensity == 0 or shake_time <= 0:
        return 0, 0
    m = int(shake_intensity)
    return random.randint(-m, m), random.randint(-m, m)

def draw_effects(screen):
    global texts, flash_alpha, flash_color
    for t in texts:
        size = 36 if t['big'] else 24
        surf = get_font(size).render(t['text'], True, t['color'])
        surf.set_alpha(int(255 * max(0, t['life'] / t['max'])))
        screen.blit(surf, surf.get_rect(center=(int(t['x']), int(t['y']))))
    if flash_alpha > 0:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(flash_color + (int(flash_alpha),))
        screen.blit(overlay, (0, 0))

def create_enemy(level):
    tpl = ENEMIES[min(level, len(ENEMIES) - 1)]
    scale = 1.0 + max(0, (level - len(ENEMIES)) * 0.15)
    return {
        'name': tpl['name'],
        'color': tpl['color'],
        'shape': tpl['shape'],
        'maxhp': int(tpl['hp'] * scale),
        'hp': int(tpl['hp'] * scale),
        'attacktime': int(tpl['atktime'] / scale),
        'attacktimer': int(tpl['atktime'] / scale),
        'attackdamage': int(tpl['atkdmg'] * scale),
        'bob': random.random() * math.tau,
        'hurtflash': 0
    }

def update_enemy(enemy, dt):
    enemy['attacktimer'] -= dt
    if enemy['hurtflash'] > 0:
        enemy['hurtflash'] = max(0, enemy['hurtflash'] - dt)

def take_damage_enemy(enemy, dmg):
    enemy['hp'] = max(0, enemy['hp'] - int(dmg))
    if dmg > 0:
        enemy['hurtflash'] = 280

def attack_ready_enemy(enemy):
    return enemy['attacktimer'] <= 0

def reset_attack_enemy(enemy):
    enemy['attacktimer'] = enemy['attacktime']

def draw_enemy(screen, enemy, cx, cy):
    t = pygame.time.get_ticks() / 420.0
    y = int(cy + math.sin(t * 2 * enemy['bob']) * 6)
    img = get_sprite(enemy['name'].lower().replace(' ', ''))
    if img is not None:
        rect = img.get_rect(center=(cx, y))
        if enemy['hurtflash'] > 0:
            tinted = img.copy()
            a = int(150 * (enemy['hurtflash'] / 280))
            tinted.fill((255, 100, 100, a), special_flags=pygame.BLEND_RGBA_ADD)
            screen.blit(tinted, rect)
        else:
            screen.blit(img, rect)
        draw_text(screen, enemy['name'], 18, WHITE, center=(cx, cy - 90))
        return
    color = enemy['color'] if enemy['hurtflash'] == 0 else tuple(min(255, int(c + (255 - c) * (enemy['hurtflash'] / 280))) for c in enemy['color'])
    dark = tuple(max(0, int(c * 0.55)) for c in color)
    if enemy['shape'] == 'blob':
        pygame.draw.circle(screen, dark, (cx, y), 6, 42)
        pygame.draw.circle(screen, color, (cx, y), 42)
        pygame.draw.circle(screen, WHITE, (cx - 13, y - 8), 6)
        pygame.draw.circle(screen, WHITE, (cx + 13, y - 8), 6)
        pygame.draw.circle(screen, (20, 20, 30), (cx - 13, y - 8), 3)
        pygame.draw.circle(screen, (20, 20, 30), (cx + 13, y - 8), 3)
        pygame.draw.polygon(screen, color, [(cx - 40, y - 10), (cx - 55, y - 40), (cx - 28, y - 28)])
        pygame.draw.polygon(screen, color, [(cx + 40, y - 10), (cx + 55, y - 40), (cx + 28, y - 28)])
    elif enemy['shape'] == 'bigblob':
        pygame.draw.circle(screen, dark, (cx, y), 8, 58)
        pygame.draw.circle(screen, color, (cx, y), 58)
        pygame.draw.circle(screen, WHITE, (cx - 20, y - 12), 8)
        pygame.draw.circle(screen, WHITE, (cx + 20, y - 12), 8)
        pygame.draw.circle(screen, (20, 20, 30), (cx - 20, y - 12), 4)
        pygame.draw.circle(screen, (20, 20, 30), (cx + 20, y - 12), 4)
        pygame.draw.rect(screen, (40, 20, 20), (cx - 22, y + 18, 44, 8))
    elif enemy['shape'] == 'ghost':
        pygame.draw.circle(screen, color, (cx, y - 10), 48)
        pts = [(cx - 48, y - 10)]
        for i in range(7):
            px = cx - 48 + 96 * (i / 6)
            py = y + 40 + (10 if i == 2 else -4)
            pts.append((int(px), int(py)))
        pts.append((cx + 48, y - 10))
        pygame.draw.polygon(screen, color, pts)
        pygame.draw.circle(screen, (20, 20, 60), (cx - 16, y - 16), 7)
        pygame.draw.circle(screen, (20, 20, 60), (cx + 16, y - 16), 7)
    elif enemy['shape'] == 'dragon':
        wing = tuple(max(0, int(c * 0.6)) for c in color)
        pygame.draw.polygon(screen, wing, [(cx - 40, y), (cx - 95, y - 35), (cx - 70, y - 10), (cx - 95, y + 10), (cx - 30, y + 20)])
        pygame.draw.polygon(screen, wing, [(cx + 40, y), (cx + 95, y - 35), (cx + 70, y - 10), (cx + 95, y + 10), (cx + 30, y + 20)])
        pygame.draw.circle(screen, dark, (cx, y + 18), 54)
        pygame.draw.circle(screen, color, (cx, y + 10), 52)
        pygame.draw.circle(screen, color, (cx, y - 30), 28)
        pygame.draw.polygon(screen, (60, 30, 30), [(cx - 20, y - 48), (cx - 10, y - 70), (cx - 6, y - 46)])
        pygame.draw.polygon(screen, (60, 30, 30), [(cx + 20, y - 48), (cx + 10, y - 70), (cx + 6, y - 46)])
        pygame.draw.circle(screen, (255, 230, 60), (cx - 9, y - 32), 6)
        pygame.draw.circle(screen, (255, 230, 60), (cx + 9, y - 32), 6)
    draw_text(screen, enemy['name'], 18, WHITE, center=(cx, cy - 80))

def create_stats():
    return {
        'correctchars': 0,
        'typedchars': 0,
        'mistakes': 0,
        'words': 0,
        'timems': 0,
        'damage': 0
    }

def get_accuracy(stats):
    if stats['typedchars'] == 0:
        return 100.0
    return max(0.0, stats['correctchars'] / stats['typedchars'] * 100.0)

def get_wpm(stats):
    if stats['timems'] == 0:
        return 0.0
    return stats['correctchars'] / 5.0 * 60000.0 / stats['timems']

state = {'scene': 'splash', 'splashsel': 0, 'words': None, 'game': None, 'finishedgame': None}
state['words'] = loadwords()
playerhp = 100
playermaxhp = 100
level = 0
enemy = None
victory = False
stats = create_stats()
combo = 0
combomul = 1.0
word = ''
userinput = ''
wordstart = 0
wordtotal = 0
wordleft = 0
music_on = True

try:
    pygame.mixer.init()
    pygame.mixer.music.load(MUSICPATH)
    pygame.mixer.music.play(-1)
    pygame.mixer.music.set_volume(0.5)
except:
    pass

def start_splash():
    state['scene'] = 'splash'
    state['splashsel'] = 0

def handle_splash(event):
    if event.type != pygame.KEYDOWN:
        return
    if event.key in (pygame.K_UP, pygame.K_w):
        state['splashsel'] = (state['splashsel'] - 1) % 2
    elif event.key in (pygame.K_DOWN, pygame.K_s):
        state['splashsel'] = (state['splashsel'] + 1) % 2
    elif event.key == pygame.K_1 or (event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE) and state['splashsel'] == 0):
        start_game_1p()
    elif event.key in [pygame.K_m, pygame.K_2] or (event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE) and state['splashsel'] == 1):
        global music_on
        music_on = not music_on
        if music_on:
            pygame.mixer.music.unpause()
        else:
            pygame.mixer.music.pause()

def update_splash(dt):
    pass

def draw_splash(screen):
    draw_background(screen)
    pulse = 1.0 + 0.04 * math.sin(pygame.time.get_ticks() / 350.0)
    draw_text(screen, 'TYPING COMBAT', int(88 * pulse), CYAN, center=(WIDTH // 2, 130))
    draw_text(screen, 'Type words. Slay monsters. Dont miss a beat.', 22, DIM, center=(WIDTH // 2, 190))
    labels = ['PLAY', 'MUSIC OFF' if not music_on else 'MUSIC ON']
    for i, label in enumerate(labels):
        y = 300 + i * 104
        rect = pygame.Rect(WIDTH // 2 - 180, y, 360, 80)
        sel = i == state['splashsel']
        if sel:
            pygame.draw.rect(screen, (60, 70, 120), rect, border_radius=14)
            pygame.draw.rect(screen, CYAN, rect, 3, border_radius=14)
        else:
            pygame.draw.rect(screen, (30, 34, 56), rect, border_radius=14)
            pygame.draw.rect(screen, (80, 90, 120), rect, 2, border_radius=14)
        draw_text(screen, label, 36, WHITE if sel else DIM, center=rect.center)
    draw_text(screen, 'UP/DOWN or WS to choose ENTER to confirm M to toggle music ESC to quit', 18, DIM, center=(WIDTH // 2, HEIGHT - 60))
    draw_text(screen, 'Mistakes reduce damage Combos multiply it Timer pushes you', 16, (100, 110, 140), center=(WIDTH // 2, HEIGHT - 36))

def start_game_1p():
    global playerhp, playermaxhp, level, enemy, victory, stats, combo, combomul, word, userinput, wordstart, wordtotal, wordleft
    state['scene'] = 'game'
    playerhp = 100
    playermaxhp = 100
    level = 0
    enemy = create_enemy(0)
    victory = False
    stats = create_stats()
    combo = 0
    combomul = 1.0
    pick_word()

def pick_word():
    global word, wordstart, wordtotal, wordleft, userinput
    diff = 'short' if level == 0 else 'medium' if level < 4 else 'long'
    pool = state['words'].get(diff) or state['words'].get('medium') or ['type']
    word = random.choice(pool)
    userinput = ''
    wordstart = pygame.time.get_ticks()
    basems = 2200
    perchar = 700
    wordtotal = max(4000, basems + len(word) * perchar)
    wordleft = wordtotal

def set_combo(perfect):
    global combo, combomul
    combo += 1 if perfect else 0
    i = min(max(0, combo - 1), len(COMBOTIERS) - 1)
    combomul = COMBOTIERS[i]

def record_stats(typed, lev):
    stats['words'] += 1
    stats['typedchars'] = max(len(typed), 1)
    stats['correctchars'] = max(0, len(word) - lev)
    stats['mistakes'] = lev
    stats['timems'] = max(0, pygame.time.get_ticks() - wordstart)

def submit_1p():
    global userinput, level, enemy, victory, wordleft
    typed = userinput
    lev = levenshtein(word, typed)
    record_stats(typed, lev)
    base = computedamage(word, typed)
    perfect = lev == 0
    set_combo(perfect)
    dmg = int(round(base * combomul))
    stats['damage'] += dmg
    if dmg > 0:
        take_damage_enemy(enemy, dmg)
        shake_effects(5 + min(14, dmg) / 6, 220)
        txt = 'PERFECT! -{}' if perfect else '-{}'.format(dmg)
        add_text_effects(WIDTH // 2, 210, txt, GREEN if perfect else YELLOW, big=perfect)
        flash_effects(100 if perfect else 60, (200, 240, 255))
    else:
        add_text_effects(WIDTH // 2, 230, 'MISS', RED)
    if enemy['hp'] <= 0:
        level += 1
        if level >= MAXENEMIES:
            victory = True
            state['finishedgame'] = {
                'mode': '1P', 'victory': True, 'level': level, 'stats': stats
            }
            state['scene'] = 'gameover'
            return
        enemy = create_enemy(level)
    pick_word()

def hurt_player_1p(amount):
    global playerhp, victory
    playerhp = max(0, playerhp - amount)
    shake_effects(10, 260)
    flash_effects(120, (255, 80, 80))
    add_text_effects(WIDTH // 2, HEIGHT - 120, '-{} HP'.format(amount), RED, big=True)
    if playerhp <= 0:
        victory = False
        state['finishedgame'] = {
            'mode': '1P', 'victory': False, 'level': level, 'stats': stats
        }
        state['scene'] = 'gameover'

def handle_game(event):
    global userinput
    if event.type != pygame.KEYDOWN:
        return
    if event.key == pygame.K_ESCAPE:
        pygame.event.post(pygame.event.Event(pygame.QUIT))
        return
    if event.key == pygame.K_BACKSPACE:
        userinput = userinput[:-1]
        return
    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
        if userinput:
            submit_1p()
        return
    ch = event.unicode
    if ch and ch.isprintable() and ch != ' ' and len(userinput) < 40:
        userinput += ch.lower()

def update_game(dt):
    global wordleft, combo, combomul, playerhp, level, enemy, victory, word

    if wordleft <= 0:
        combo = 0
        combomul = 1.0
        hurt_player_1p(enemy['attackdamage'])
        if state['scene'] != 'gameover':
            pick_word()

    update_effects(dt)
    wordleft = max(0, wordleft - dt)
    update_enemy(enemy, dt)

    if attack_ready_enemy(enemy):
        combo = 0
        combomul = 1.0
        hurt_player_1p(int(enemy['attackdamage'] * 0.6))
        reset_attack_enemy(enemy)

    if userinput == word and userinput != "":
        submit_1p()

def draw_game(screen):
    ox, oy = get_offset_effects()
    draw_background(screen)
    draw_text(screen, 'Enemy {}/{}'.format(level + 1, MAXENEMIES), 18, DIM, topleft=(20, 14))
    draw_healthbar(screen, WIDTH // 2 - 200, 40, 400, 22, enemy['hp'], enemy['maxhp'], label=enemy['name'])
    draw_enemy(screen, enemy, WIDTH // 2 + ox, 190 + oy)
    box = pygame.Rect(60, 330, WIDTH - 120, 110)
    pygame.draw.rect(screen, (20, 24, 40), box, border_radius=14)
    pygame.draw.rect(screen, (60, 80, 120), box, 2, border_radius=14)
    draw_timerbar(screen, box.x + 20, box.y + 10, box.w - 40, 8, wordleft, wordtotal)
    draw_highlighted_word(screen, word, userinput, 54, WIDTH // 2 + ox, box.y + 40 + oy)
    if combomul > 1.0:
        pulse = 1.0 + 0.08 * math.sin(pygame.time.get_ticks() / 120.0)
        col = ORANGE if combomul == 3 else MAGENTA
        draw_text(screen, 'COMBO x{:.1f} ({})'.format(combomul, combo), int(32 * pulse), col, center=(WIDTH // 2, 476))
    elif combo > 1:
        draw_text(screen, '{} in a row! Keep going for bonus.'.format(combo), 18, DIM, center=(WIDTH // 2, 476))
    draw_healthbar(screen, WIDTH // 2 - 180, HEIGHT - 60, 360, 26, playerhp, playermaxhp, label='YOU')
    draw_effects(screen)
    draw_text(screen, 'Type the word BACKSPACE to fix ENTER to attack ESC to quit', 14, (100, 110, 140), center=(WIDTH // 2, HEIGHT - 22))

def handle_gameover(event):
    if event.type != pygame.KEYDOWN:
        return
    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
        start_splash()
    elif event.key == pygame.K_r:
        start_game_1p()
    elif event.key == pygame.K_ESCAPE:
        pygame.event.post(pygame.event.Event(pygame.QUIT))

def update_gameover(dt):
    pass

def draw_gameover(screen):
    draw_background(screen)
    g = state['finishedgame']
    title = 'VICTORY' if g['victory'] else 'DEFEAT'
    col = GREEN if g['victory'] else RED
    draw_text(screen, title, 96, col, center=(WIDTH // 2, 120))
    draw_text(screen, 'All enemies vanquished!' if g['victory'] else 'Your HP reached zero...', 24, DIM, center=(WIDTH // 2, 190))
    rect = pygame.Rect(WIDTH // 2 - 260, 240, 520, 280)
    rows = get_stats_rows(g['stats'])
    rows.append(('Enemies defeated', str(g['level'])))
    draw_stats_card(screen, rect, 'Your performance', rows)
    draw_text(screen, 'ENTER - back to menu R - restart ESC - quit', 18, DIM, center=(WIDTH // 2, HEIGHT - 40))

def get_stats_rows(s):
    return [
        ('WPM', '{:.1f}'.format(get_wpm(s))),
        ('Accuracy', '{:.1f}%'.format(get_accuracy(s))),
        ('Words submitted', str(s['words'])),
        ('Total mistakes', str(s['mistakes'])),
        ('Damage dealt', str(s['damage']))
    ]

def draw_stats_card(screen, rect, header, rows):
    pygame.draw.rect(screen, (24, 28, 46), rect, border_radius=14)
    pygame.draw.rect(screen, (80, 100, 140), rect, 2, border_radius=14)
    draw_text(screen, header, 28, CYAN, center=(rect.centerx, rect.top + 28))
    pygame.draw.line(screen, (60, 80, 120), (rect.left + 24, rect.top + 60), (rect.right - 24, rect.top + 60), 2)
    y = rect.top + 80
    for label, value in rows:
        draw_text(screen, label, 22, DIM, topleft=(rect.left + 30, y))
        draw_text(screen, value, 22, WHITE, topright=(rect.right - 30, y))
        y += 36

SCENES = {
    'splash': (handle_splash, update_splash, draw_splash),
    'game': (handle_game, update_game, draw_game),
    'gameover': (handle_gameover, update_gameover, draw_gameover)
}

pygame.init()
pygame.display.set_caption('Typing Combat')
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
start_splash()