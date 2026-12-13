import os
import sys
import math
import array
import random
import pygame

# =============================================================================
# 1. INISIALISASI PYGAME & KONFIGURASI LAYAR
# =============================================================================
try:
    pygame.mixer.pre_init(44100, -16, 2, 512)
except Exception:
    pass

pygame.init()

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 600
FPS = 60

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Time-Travel Recount Shooter")
clock = pygame.time.Clock()

# =============================================================================
# 2. PALET WARNA & PENGATURAN FONT
# =============================================================================
COLOR_BG_TOP = (8, 12, 30)
COLOR_BG_BOTTOM = (22, 33, 62)
COLOR_PANEL_DARK = (15, 23, 42)
COLOR_PANEL_MID = (30, 41, 59)
COLOR_WHITE = (248, 250, 252)
COLOR_LIGHT_GRAY = (203, 213, 225)
COLOR_MUTED = (148, 163, 184)
COLOR_GOLD = (250, 204, 21)
COLOR_CYAN = (34, 211, 238)
COLOR_INDIGO = (79, 70, 229)
COLOR_INDIGO_HOVER = (99, 102, 241)
COLOR_ORANGE = (249, 115, 22)
COLOR_SUCCESS = (16, 185, 129)
COLOR_SUCCESS_BG = (6, 78, 59)
COLOR_DANGER = (244, 63, 94)
COLOR_DANGER_BG = (136, 19, 55)
COLOR_HEART_ACTIVE = (239, 68, 68)
COLOR_HEART_LOST = (71, 85, 105)

def get_font(size, bold=False):
    for font_name in ["segoeui", "arial", "helvetica", "dejavusans"]:
        path = pygame.font.match_font(font_name, bold=bold)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)

FONT_TITLE = get_font(32, bold=True)
FONT_SUBTITLE = get_font(18, bold=False)
FONT_HUD = get_font(18, bold=True)
FONT_ACT = get_font(14, bold=True)
FONT_QUESTION = get_font(17, bold=True)
FONT_TARGET = get_font(16, bold=True)
FONT_FEEDBACK = get_font(16, bold=False)
FONT_BTN = get_font(19, bold=True)

# =============================================================================
# 3. PEMUATAN ASET GAMBAR (.JPG) & SUARA (.MP3) DENGAN PENGAMAN (TRY-EXCEPT)
# =============================================================================
def create_gradient_bg(top_col, bottom_col):
    bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    for y in range(SCREEN_HEIGHT):
        ratio = y / SCREEN_HEIGHT
        r = int(top_col[0] + (bottom_col[0] - top_col[0]) * ratio)
        g = int(top_col[1] + (bottom_col[1] - top_col[1]) * ratio)
        b = int(top_col[2] + (bottom_col[2] - top_col[2]) * ratio)
        pygame.draw.line(bg, (r, g, b), (0, y), (SCREEN_WIDTH, y))
    return bg

def load_bg_image(filepath, fallback_top, fallback_bottom):
    try:
        if os.path.exists(filepath):
            img = pygame.image.load(filepath).convert()
            return pygame.transform.smoothscale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except Exception as e:
        print(f"[INFO] Menggunakan latar bawaan untuk '{filepath}': {e}")
    return create_gradient_bg(fallback_top, fallback_bottom)

BG_MENU = load_bg_image("bg_menu.jpg", (10, 15, 38), (38, 24, 74))
BG_STORY = load_bg_image("bg_cerita.jpg", COLOR_BG_TOP, COLOR_BG_BOTTOM)

def generate_synth_sound(freqs, duration_ms=140, volume=0.7):
    """Membuat efek suara sintetis stereo bawaan jika file MP3 tidak terbaca."""
    try:
        sample_rate = 44100
        samples = array.array("h")
        for freq in freqs:
            n_samples = int(sample_rate * (duration_ms / 1000.0))
            for i in range(n_samples):
                t = i / sample_rate
                env = max(0.0, 1.0 - (i / n_samples))
                val = math.sin(2 * math.pi * freq * t) + 0.4 * math.sin(4 * math.pi * freq * t)
                sample_val = int(max(-32767, min(32767, val * 16000 * volume * env)))
                samples.append(sample_val)  # Channel Kiri
                samples.append(sample_val)  # Channel Kanan
        return pygame.mixer.Sound(buffer=samples.tobytes())
    except Exception:
        return None

def load_sfx(filepath, fallback_freqs):
    try:
        if os.path.exists(filepath):
            snd = pygame.mixer.Sound(filepath)
            if snd.get_length() > 0.05:
                snd.set_volume(1.0)
                return snd
    except Exception as e:
        print(f"[INFO] Beralih ke efek suara bawaan untuk '{filepath}': {e}")
    return generate_synth_sound(fallback_freqs, duration_ms=150, volume=0.8)

def play_sfx(sound_obj):
    if sound_obj is not None:
        try:
            ch = pygame.mixer.find_channel(True)
            if ch:
                ch.set_volume(1.0)
                ch.play(sound_obj)
            else:
                sound_obj.play()
        except Exception:
            pass

SFX_CORRECT = load_sfx("benar.mp3", [523, 659, 784])
SFX_WRONG = load_sfx("salah.mp3", [220, 155, 110])

try:
    if os.path.exists("bgm.mp3"):
        pygame.mixer.music.load("bgm.mp3")
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1)
except Exception as e:
    print(f"[INFO] Musik latar 'bgm.mp3' dilewati: {e}")

# =============================================================================
QUESTION_BANK = [
    # --- BABAK 1: ORIENTATION ---
    {
        "act": "BABAK 1: ORIENTATION (Tokoh, Waktu & Tempat)",
        "question": "[Simple Past] 'Last summer, Arka ___ to London.'",
        "options": ["travel", "travels", "traveled", "traveling"],
        "correct_index": 2,
        "explanation": "Keterangan lampau 'Last summer' memakai Simple Past Tense (Verb 2: 'traveled')."
    },
    {
        "act": "BABAK 1: ORIENTATION (Tokoh, Waktu & Tempat)",
        "question": "[Structure] Bagian pembuka tokoh, waktu & tempat disebut...",
        "options": ["Orientation", "Complication", "Events", "Re-orientation"],
        "correct_index": 0,
        "explanation": "'Orientation' memperkenalkan Who (siapa), When (kapan), dan Where (di mana) di awal cerita."
    },
    {
        "act": "BABAK 1: ORIENTATION (Tokoh, Waktu & Tempat)",
        "question": "[Simple Present] 'The compass always ___ north.'",
        "options": ["point", "points", "pointed", "pointing"],
        "correct_index": 1,
        "explanation": "Fakta umum ('always') memakai Simple Present Tense. Subjek tunggal 'Compass' -> 'points'."
    },
    {
        "act": "BABAK 1: ORIENTATION (Tokoh, Waktu & Tempat)",
        "question": "[Auxiliary] '___ Clara know how to fix the crystal?'",
        "options": ["Do", "Does", "Have", "Has"],
        "correct_index": 1,
        "explanation": "Kalimat tanya Simple Present untuk subjek orang ketiga tunggal ('Clara') menggunakan 'Does'."
    },

    # --- BABAK 2: EVENTS ---
    {
        "act": "BABAK 2: EVENTS (Urutan Kejadian Utama)",
        "question": "[Structure] Urutan peristiwa utama dalam cerita disebut...",
        "options": ["Orientation", "Events", "Resolution", "Re-orientation"],
        "correct_index": 1,
        "explanation": "'Events' berisi rangkaian kejadian utama yang dialami tokoh secara berurutan."
    },
    {
        "act": "BABAK 2: EVENTS (Urutan Kejadian Utama)",
        "question": "[Simple Past] 'Suddenly, a spark ___ out of the panel.'",
        "options": ["fly", "flies", "flew", "flown"],
        "correct_index": 2,
        "explanation": "Irregular verb bentuk lampau (Verb 2) dari kata kerja 'fly' adalah 'flew'."
    },
    {
        "act": "BABAK 2: EVENTS (Urutan Kejadian Utama)",
        "question": "[Past Perfect] 'Before Arka arrived, the wind ___ the door.'",
        "options": ["had blown", "has blown", "have blow", "had blew"],
        "correct_index": 0,
        "explanation": "Kejadian yang selesai lebih dulu di masa lalu memakai Past Perfect: 'had + Verb 3' ('had blown')."
    },
    {
        "act": "BABAK 2: EVENTS (Urutan Kejadian Utama)",
        "question": "[Auxiliary] 'The travelers ___ three spare batteries.'",
        "options": ["has", "have", "does", "had been"],
        "correct_index": 1,
        "explanation": "Subjek jamak ('The travelers' / they) menggunakan kata kerja 'have', bukan 'has'."
    },
    {
        "act": "BABAK 2: EVENTS (Urutan Kejadian Utama)",
        "question": "[Simple Past] 'They ___ panic when the alarm rang.'",
        "options": ["do not", "does not", "did not", "had not"],
        "correct_index": 2,
        "explanation": "Bentuk negatif pada Simple Past Tense menggunakan 'did not' diikuti Verb 1 ('panic')."
    },

    # --- BABAK 3: RE-ORIENTATION ---
    {
        "act": "BABAK 3: RE-ORIENTATION (Kesimpulan & Perasaan)",
        "question": "[Past Perfect] 'After the ship ___ safely, Arka smiled.'",
        "options": ["had landed", "has land", "have landed", "had land"],
        "correct_index": 0,
        "explanation": "Kapal mendarat lebih dulu sebelum Arka tersenyum -> Past Perfect 'had landed'."
    },
    {
        "act": "BABAK 3: RE-ORIENTATION (Kesimpulan & Perasaan)",
        "question": "[Structure] Bagian penutup & kesan pribadi penulis disebut...",
        "options": ["Identification", "Orientation", "Re-orientation", "Description"],
        "correct_index": 2,
        "explanation": "'Re-orientation' adalah penutup Recount Text yang memuat kesimpulan dan perasaan tokoh."
    },
    {
        "act": "BABAK 3: RE-ORIENTATION (Kesimpulan & Perasaan)",
        "question": "[Simple Past] 'It ___ the best adventure of my life.'",
        "options": ["is", "was", "were", "has"],
        "correct_index": 1,
        "explanation": "Menceritakan pengalaman yang telah berlalu dengan subjek tunggal 'It' memakai 'was'."
    }
]


# =============================================================================
# 5. ENTITAS GAME ARCADE (PESAWAT, LASER, TARGET JAWABAN, METEOR, PARTIKEL)
# =============================================================================
class Star:
    """Bintang latar belakang bergerak untuk efek kecepatan luar angkasa."""
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT)
        self.speed = random.uniform(1.0, 4.0)
        self.size = 1 if self.speed < 2.2 else 2
        brightness = random.randint(130, 255)
        self.color = (brightness, brightness, min(255, brightness + 20))

    def update(self):
        self.y += self.speed
        if self.y > SCREEN_HEIGHT:
            self.y = 0
            self.x = random.randint(0, SCREEN_WIDTH)

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)


class Particle:
    """Efek ledakan partikel saat laser mengenai kapsul jawaban atau meteor."""
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2.0, 6.5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.randint(20, 38)
        self.max_life = self.life
        self.color = color
        self.radius = random.randint(3, 6)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.95
        self.vy *= 0.95
        self.life -= 1

    def draw(self, surface):
        if self.life > 0:
            alpha = int(255 * (self.life / self.max_life))
            surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*self.color[:3], alpha), (self.radius, self.radius), self.radius)
            surface.blit(surf, (int(self.x - self.radius), int(self.y - self.radius)))


class Laser:
    """Proyektil laser energi yang ditembakkan oleh pesawat pemain."""
    def __init__(self, x, y):
        self.rect = pygame.Rect(x - 3, y - 18, 6, 20)
        self.speed = 11

    def update(self):
        self.rect.y -= self.speed

    def draw(self, surface):
        # Efek cahaya luar laser
        glow = pygame.Rect(self.rect.x - 2, self.rect.y - 2, self.rect.width + 4, self.rect.height + 4)
        pygame.draw.rect(surface, COLOR_CYAN, glow, border_radius=4)
        pygame.draw.rect(surface, COLOR_WHITE, self.rect, border_radius=3)


class AnswerPod:
    """
    Kapsul Energi Jawaban yang turun dari atas layar.
    Pemain harus menembak kapsul yang memuat jawaban yang benar!
    """
    def __init__(self, index, label, text, x_center, y_start, speed):
        self.index = index
        self.label = label  # A, B, C, D
        self.text = text
        self.width = 185
        self.height = 64
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.rect.centerx = x_center
        self.rect.y = y_start
        self.speed = speed
        self.wobble_offset = random.uniform(0, math.pi * 2)
        self.base_x = x_center
        self.hit_flash = 0

    def update(self, tick):
        self.rect.y += self.speed
        # Gerakan mengambang halus ke kiri-kanan
        self.rect.centerx = int(self.base_x + math.sin(tick * 0.04 + self.wobble_offset) * 14)

    def draw(self, surface):
        # Warna kapsul bervariasi sedikit namun tetap harmonis
        border_col = COLOR_GOLD if self.hit_flash > 0 else COLOR_CYAN
        bg_col = (20, 35, 68)

        panel = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(panel, (*bg_col, 235), panel.get_rect(), border_radius=12)
        pygame.draw.rect(panel, border_col, panel.get_rect(), width=2, border_radius=12)
        surface.blit(panel, self.rect.topleft)

        # Badge Huruf (A/B/C/D) di bagian atas kapsul
        badge_rect = pygame.Rect(self.rect.x + 8, self.rect.y + 6, 26, 22)
        pygame.draw.rect(surface, COLOR_INDIGO, badge_rect, border_radius=6)
        lbl_surf = FONT_ACT.render(self.label, True, COLOR_WHITE)
        surface.blit(lbl_surf, lbl_surf.get_rect(center=badge_rect.center))

        # Teks Opsi Jawaban (Otomatis menyesuaikan agar tidak meluber)
        txt_surf = FONT_TARGET.render(self.text, True, COLOR_WHITE)
        if txt_surf.get_width() > self.width - 16:
            # Perkecil font sedikit jika teks agak panjang
            small_font = get_font(14, bold=True)
            txt_surf = small_font.render(self.text, True, COLOR_WHITE)

        txt_rect = txt_surf.get_rect(center=(self.rect.centerx, self.rect.y + 44))
        surface.blit(txt_surf, txt_rect)


class HazardMeteor:
    """Meteor gangguan yang bisa dihindari atau ditembak hancur untuk bonus poin +2."""
    def __init__(self):
        self.radius = random.randint(15, 22)
        self.x = random.randint(60, SCREEN_WIDTH - 60)
        self.y = random.randint(-120, -30)
        self.speed = random.uniform(1.5, 2.6)
        self.angle = 0
        self.rot_speed = random.uniform(-3, 3)

    def update(self):
        self.y += self.speed
        self.angle += self.rot_speed

    def get_rect(self):
        return pygame.Rect(self.x - self.radius + 4, self.y - self.radius + 4,
                           (self.radius - 4) * 2, (self.radius - 4) * 2)

    def draw(self, surface):
        points = []
        for i in range(7):
            a = math.radians(self.angle + i * (360 / 7))
            r = self.radius if i % 2 == 0 else self.radius * 0.78
            px = self.x + math.cos(a) * r
            py = self.y + math.sin(a) * r
            points.append((px, py))
        pygame.draw.polygon(surface, (120, 53, 15), points)
        pygame.draw.polygon(surface, COLOR_ORANGE, points, 2)


class ChronoShip:
    """Pesawat Mesin Waktu milik pemain di bagian bawah layar."""
    def __init__(self):
        self.width = 56
        self.height = 48
        # Posisi pesawat dinaikkan sedikit agar tidak tertutup tombol kontrol HP di bawah
        self.rect = pygame.Rect(SCREEN_WIDTH // 2 - 28, SCREEN_HEIGHT - 125, self.width, self.height)
        self.speed = 7
        self.invulnerable_timer = 0

    def update(self, keys, move_left=False, move_right=False):
        if keys[pygame.K_LEFT] or keys[pygame.K_a] or move_left:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d] or move_right:
            self.rect.x += self.speed

        # Batasi agar pesawat tidak keluar layar
        if self.rect.left < 20:
            self.rect.left = 20
        if self.rect.right > SCREEN_WIDTH - 20:
            self.rect.right = SCREEN_WIDTH - 20

        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= 1

    def draw(self, surface, tick):
        # Efek berkedip jika baru terkena meteor
        if self.invulnerable_timer > 0 and (tick // 4) % 2 == 0:
            return

        cx, cy = self.rect.centerx, self.rect.centery

        # Api pendorong mesin di belakang pesawat
        flame_h = random.randint(10, 18)
        pygame.draw.polygon(surface, COLOR_ORANGE, [
            (cx - 10, self.rect.bottom - 4),
            (cx + 10, self.rect.bottom - 4),
            (cx, self.rect.bottom + flame_h)
        ])
        pygame.draw.polygon(surface, COLOR_GOLD, [
            (cx - 5, self.rect.bottom - 4),
            (cx + 5, self.rect.bottom - 4),
            (cx, self.rect.bottom + flame_h - 5)
        ])

        # Sayap Pesawat
        pygame.draw.polygon(surface, COLOR_INDIGO, [
            (cx, self.rect.top + 8),
            (self.rect.left, self.rect.bottom - 6),
            (self.rect.right, self.rect.bottom - 6)
        ])
        pygame.draw.polygon(surface, COLOR_CYAN, [
            (cx, self.rect.top + 8),
            (self.rect.left, self.rect.bottom - 6),
            (self.rect.right, self.rect.bottom - 6)
        ], 2)

        # Badan Utama & Kokpit
        pygame.draw.polygon(surface, COLOR_WHITE, [
            (cx, self.rect.top),
            (cx - 12, self.rect.bottom - 4),
            (cx + 12, self.rect.bottom - 4)
        ])
        pygame.draw.ellipse(surface, COLOR_CYAN, (cx - 5, cy - 6, 10, 16))


# =============================================================================
# 6. FUNGSI BANTU UI & WORD WRAP
# =============================================================================
def draw_rounded_panel(surface, rect, bg_color, border_color=None, border_width=2, radius=12, alpha=230):
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(panel, (*bg_color[:3], alpha), panel.get_rect(), border_radius=radius)
    if border_color:
        pygame.draw.rect(panel, border_color, panel.get_rect(), width=border_width, border_radius=radius)
    surface.blit(panel, rect.topleft)


def draw_wrapped_text(surface, text, font, color, rect, line_spacing=4):
    words = text.split(" ")
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        if font.size(test_line)[0] <= rect.width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
                current_line = [word]
            else:
                lines.append(word)
    if current_line:
        lines.append(" ".join(current_line))

    y = rect.top
    line_h = font.get_linesize() + line_spacing
    for line in lines:
        if y + line_h > rect.bottom + 4:
            break
        surf = font.render(line, True, color)
        surface.blit(surf, (rect.left, y))
        y += line_h


def draw_heart(surface, x, y, size, active=True):
    color = COLOR_HEART_ACTIVE if active else COLOR_HEART_LOST
    r = size // 4
    pygame.draw.circle(surface, color, (x - r, y - r // 2), r)
    pygame.draw.circle(surface, color, (x + r, y - r // 2), r)
    pygame.draw.polygon(surface, color, [
        (x - size // 2, y - r // 4),
        (x + size // 2, y - r // 4),
        (x, y + size // 2 + 2)
    ])


def draw_button(surface, rect, text, font, mouse_pos, base_color=COLOR_INDIGO,
                hover_color=COLOR_INDIGO_HOVER, border_color=COLOR_CYAN):
    hovered = rect.collidepoint(mouse_pos)
    bg = hover_color if hovered else base_color
    draw_rounded_panel(surface, rect, bg, border_color=border_color, border_width=2, radius=10, alpha=245)
    txt = font.render(text, True, COLOR_WHITE)
    surface.blit(txt, txt.get_rect(center=rect.center))
    return hovered


def get_grade_info(score, max_score):
    pct = (score / max_score) * 100 if max_score > 0 else 0
    if pct >= 90:
        return "S / A (Ace Time-Pilot - Luar Biasa!)", COLOR_GOLD
    elif pct >= 75:
        return "B (Chrono Commander - Sangat Baik!)", COLOR_CYAN
    elif pct >= 60:
        return "C (Space Cadet - Cukup Baik)", COLOR_SUCCESS
    else:
        return "D (Rookie Pilot - Ayo Berlatih Lagi!)", COLOR_DANGER


# =============================================================================
# 7. KELAS UTAMA GAME SHOOTER
# =============================================================================
class TimeTravelShooterGame:
    def __init__(self):
        self.state = "MENU"  # MENU, PLAYING, FEEDBACK_CORRECT, FEEDBACK_WRONG, END
        self.player_name = ""
        self.input_active = True
        self.name_warning = False
        self.stars = [Star() for _ in range(55)]
        self.tick = 0
        self.active_waves = []
        self.reset_game()

    def reset_game(self):
        self.score = 0
        self.lives = 3
        self.max_lives = 3
        self.wave_idx = 0
        # Ambil 10 soal secara acak dari QUESTION_BANK agar urutan soal tiap pemain berbeda
        self.active_waves = random.sample(QUESTION_BANK, 10)
        self.ship = ChronoShip()
        self.lasers = []
        self.pods = []
        self.meteors = []
        self.particles = []
        self.last_shot_time = 0
        self.meteor_spawn_timer = 0
        self.feedback_timer = 0
        self.feedback_reason = ""
        self.is_victory = False
        # Rect untuk tombol sentuh layar (Mobile & Mouse friendly)
        self.btn_left_rect = pygame.Rect(20, SCREEN_HEIGHT - 64, 110, 50)
        self.btn_right_rect = pygame.Rect(145, SCREEN_HEIGHT - 64, 110, 50)
        self.btn_fire_rect = pygame.Rect(SCREEN_WIDTH - 155, SCREEN_HEIGHT - 64, 135, 50)
        self.is_dragging_ship = False
        self.spawn_wave_pods()

    def spawn_wave_pods(self):
        """Memunculkan 4 kapsul jawaban (A, B, C, D) di bagian atas arena."""
        self.pods.clear()
        self.lasers.clear()
        if self.wave_idx >= len(self.active_waves):
            return

        wave = self.active_waves[self.wave_idx]
        labels = ["A", "B", "C", "D"]
        # Posisi X terbagi rata menjadi 4 jalur
        lane_x = [135, 345, 555, 765]
        # Kecepatan turun diperlambat agar pemain sempat membaca soal & membidik dengan tenang
        fall_speed = 0.28 + (self.wave_idx * 0.012)

        for i, opt_text in enumerate(wave["options"]):
            # Mulai sedikit lebih tinggi dari balik panel atas agar muncul perlahan
            start_y = 115 - (i % 2) * 14
            pod = AnswerPod(i, labels[i], opt_text, lane_x[i], start_y, fall_speed)
            self.pods.append(pod)

    def spawn_explosion(self, x, y, color, count=22):
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def fire_laser(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot_time >= 260:  # Cooldown tembakan 0.26 detik
            self.lasers.append(Laser(self.ship.rect.centerx, self.ship.rect.top))
            self.last_shot_time = now

    def trigger_wrong_answer(self, reason_text):
        play_sfx(SFX_WRONG)
        self.lives -= 1
        self.feedback_reason = reason_text
        self.state = "FEEDBACK_WRONG"

    def advance_wave(self):
        if self.lives <= 0:
            self.is_victory = False
            self.state = "END"
            return

        self.wave_idx += 1
        if self.wave_idx >= len(self.active_waves):
            self.is_victory = True
            self.state = "END"
        else:
            self.spawn_wave_pods()
            self.state = "PLAYING"

    # -------------------------------------------------------------------------
    # UPDATE LOGIKA ARCADE SAAT BERMAIN
    # -------------------------------------------------------------------------
    def update_gameplay(self):
        keys = pygame.key.get_pressed()
        mouse_pressed = pygame.mouse.get_pressed()[0]
        mouse_pos = pygame.mouse.get_pos()

        # Cek tombol virtual layar sentuh / klik tahan pada tombol KIRI, KANAN, TEMBAK
        touch_left = mouse_pressed and self.btn_left_rect.collidepoint(mouse_pos)
        touch_right = mouse_pressed and self.btn_right_rect.collidepoint(mouse_pos)
        touch_fire = mouse_pressed and self.btn_fire_rect.collidepoint(mouse_pos)

        # Jika pemain menyentuh & menggeser layar di area arena, pesawat mengikuti jari
        if self.is_dragging_ship and mouse_pressed and not (touch_left or touch_right or touch_fire):
            self.ship.rect.centerx = max(48, min(SCREEN_WIDTH - 48, mouse_pos[0]))

        self.ship.update(keys, move_left=touch_left, move_right=touch_right)

        # Tahan Spasi atau tombol TEMBAK di layar untuk menembak beruntun
        if keys[pygame.K_SPACE] or touch_fire:
            self.fire_laser()

        # Update Laser
        for laser in self.lasers[:]:
            laser.update()
            if laser.rect.bottom < 125:  # Hilang jika masuk ke panel soal atas
                self.lasers.remove(laser)

        # Spawn Meteor Gangguan secara berkala (jeda lebih lama agar tidak terlalu ramai)
        self.meteor_spawn_timer += 1
        if self.meteor_spawn_timer >= 150:
            self.meteors.append(HazardMeteor())
            self.meteor_spawn_timer = 0

        # Update Meteor & Cek Tabrakan dengan Laser / Pesawat
        for meteor in self.meteors[:]:
            meteor.update()
            m_rect = meteor.get_rect()

            if meteor.y - meteor.radius > SCREEN_HEIGHT:
                self.meteors.remove(meteor)
                continue

            # Laser menembak meteor (+2 poin bonus!)
            hit_by_laser = False
            for laser in self.lasers[:]:
                if m_rect.colliderect(laser.rect):
                    self.lasers.remove(laser)
                    self.spawn_explosion(meteor.x, meteor.y, COLOR_ORANGE, 14)
                    self.score += 2
                    hit_by_laser = True
                    break
            if hit_by_laser:
                self.meteors.remove(meteor)
                continue

            # Meteor menabrak pesawat pemain
            if m_rect.colliderect(self.ship.rect) and self.ship.invulnerable_timer == 0:
                self.meteors.remove(meteor)
                self.spawn_explosion(self.ship.rect.centerx, self.ship.rect.centery, COLOR_DANGER, 25)
                self.ship.invulnerable_timer = 90
                play_sfx(SFX_WRONG)
                self.lives -= 1
                if self.lives <= 0:
                    self.is_victory = False
                    self.state = "END"
                    return

        # Update Kapsul Jawaban & Cek Tembakan Laser
        wave = self.active_waves[self.wave_idx]
        correct_idx = wave["correct_index"]

        for pod in self.pods:
            pod.update(self.tick)

            # Jika kapsul jawaban mencapai garis pertahanan (di atas tombol kontrol HP)
            if pod.rect.bottom >= SCREEN_HEIGHT - 75:
                self.spawn_explosion(pod.rect.centerx, pod.rect.centery, COLOR_DANGER, 30)
                self.trigger_wrong_answer(
                    f"Waktu habis! Kapsul jawaban melewati batas pertahanan.\n{wave['explanation']}"
                )
                return

            # Cek apakah laser mengenai kapsul ini
            for laser in self.lasers[:]:
                if pod.rect.colliderect(laser.rect):
                    self.lasers.remove(laser)
                    if pod.index == correct_idx:
                        # TEMBAKAN TEPAT SASARAN!
                        play_sfx(SFX_CORRECT)
                        self.score += 10
                        self.spawn_explosion(pod.rect.centerx, pod.rect.centery, COLOR_SUCCESS, 35)
                        self.state = "FEEDBACK_CORRECT"
                        self.feedback_timer = pygame.time.get_ticks()
                        return
                    else:
                        # SALAH TEMBAK KAPSUL!
                        self.spawn_explosion(pod.rect.centerx, pod.rect.centery, COLOR_DANGER, 30)
                        chosen_label = f"{pod.label}. {pod.text}"
                        self.trigger_wrong_answer(
                            f"Kamu menembak '{chosen_label}' (Kurang tepat).\n{wave['explanation']}"
                        )
                        return

    # -------------------------------------------------------------------------
    # RENDER LAYAR MENU AWAL
    # -------------------------------------------------------------------------
    def draw_menu(self, mouse_pos):
        screen.blit(BG_MENU, (0, 0))
        for star in self.stars:
            star.draw(screen)

        box = pygame.Rect(100, 55, 700, 490)
        draw_rounded_panel(screen, box, COLOR_PANEL_DARK, border_color=COLOR_CYAN, border_width=2, radius=18, alpha=230)

        badge = pygame.Rect(295, 78, 310, 30)
        draw_rounded_panel(screen, badge, COLOR_INDIGO, border_color=COLOR_CYAN, border_width=1, radius=15, alpha=245)
        b_txt = FONT_ACT.render("Luthfiyah Humairah", True, COLOR_WHITE)
        screen.blit(b_txt, b_txt.get_rect(center=badge.center))

        title = FONT_TITLE.render("Time-Travel Recount Shooter", True, COLOR_GOLD)
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 142)))

        sub = FONT_SUBTITLE.render("Kendalikan Pesawat Waktu & Tembak Kapsul Jawaban yang Benar!", True, COLOR_LIGHT_GRAY)
        screen.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, 180)))

        # Kotak Panduan Kontrol Game
        ctrl_box = pygame.Rect(150, 205, 600, 74)
        draw_rounded_panel(screen, ctrl_box, COLOR_PANEL_MID, border_color=(71, 85, 105), border_width=1, radius=10, alpha=235)
        c1 = FONT_ACT.render("KONTROL HP / SENTUH:  Geser Jari di Layar atau Tekan Tombol [< KIRI] [KANAN >]", True, COLOR_CYAN)
        c2 = FONT_ACT.render("KONTROL LAPTOP & TEMBAK:  Tombol [A/D] / Panah  |  Tembak: [TEMBAK] / [SPASI]", True, COLOR_GOLD)
        screen.blit(c1, c1.get_rect(center=(SCREEN_WIDTH // 2, 228)))
        screen.blit(c2, c2.get_rect(center=(SCREEN_WIDTH // 2, 256)))

        # Input Nama Pilot
        lbl = FONT_HUD.render("Masukkan Nama Pilot Penjelajah Waktu:", True, COLOR_WHITE)
        screen.blit(lbl, lbl.get_rect(center=(SCREEN_WIDTH // 2, 306)))

        input_rect = pygame.Rect(230, 326, 440, 46)
        b_col = COLOR_CYAN if self.input_active else COLOR_MUTED
        draw_rounded_panel(screen, input_rect, COLOR_PANEL_MID, border_color=b_col, border_width=2, radius=10, alpha=250)

        cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 and self.input_active else ""
        if self.player_name:
            n_surf = FONT_BTN.render(self.player_name + cursor, True, COLOR_WHITE)
        else:
            n_surf = FONT_SUBTITLE.render("Ketik namamu di sini..." + cursor, True, COLOR_MUTED)
        screen.blit(n_surf, (input_rect.left + 16, input_rect.centery - n_surf.get_height() // 2))

        if self.name_warning:
            warn = FONT_ACT.render("* Ketik nama pilot terlebih dahulu sebelum terbang!", True, COLOR_DANGER)
            screen.blit(warn, warn.get_rect(center=(SCREEN_WIDTH // 2, 386)))

        start_btn = pygame.Rect(290, 410, 320, 52)
        draw_button(screen, start_btn, "Luncurkan Pesawat!", FONT_BTN, mouse_pos,
                    base_color=COLOR_SUCCESS, hover_color=(5, 150, 105), border_color=(110, 231, 183))

        foot = FONT_ACT.render("3 Babak (Orientation - Events - Re-orientation)", True, COLOR_MUTED)
        screen.blit(foot, foot.get_rect(center=(SCREEN_WIDTH // 2, 502)))

        return input_rect, start_btn

    # -------------------------------------------------------------------------
    # RENDER LAYAR PERMAINAN ARCADE
    # -------------------------------------------------------------------------
    def draw_gameplay(self, mouse_pos):
        screen.blit(BG_STORY, (0, 0))
        for star in self.stars:
            star.draw(screen)

        wave = self.active_waves[self.wave_idx]

        # Garis batas pertahanan bawah (di atas panel kontrol sentuh HP)
        defense_y = SCREEN_HEIGHT - 75
        pygame.draw.line(screen, (244, 63, 94, 150), (0, defense_y), (SCREEN_WIDTH, defense_y), 2)

        # Gambar Meteor, Kapsul Jawaban, Laser, Pesawat, dan Partikel
        for meteor in self.meteors:
            meteor.draw(screen)
        for pod in self.pods:
            pod.draw(screen)
        for laser in self.lasers:
            laser.draw(screen)
        self.ship.draw(screen, self.tick)
        for p in self.particles:
            p.draw(screen)

        # --- TOMBOL KONTROL SENTUH UNTUK HP / LAYAR SENTUH ---
        mouse_pressed = pygame.mouse.get_pressed()[0]
        left_active = mouse_pressed and self.btn_left_rect.collidepoint(mouse_pos)
        right_active = mouse_pressed and self.btn_right_rect.collidepoint(mouse_pos)
        fire_active = mouse_pressed and self.btn_fire_rect.collidepoint(mouse_pos)

        draw_rounded_panel(screen, self.btn_left_rect,
                           COLOR_CYAN if left_active else COLOR_PANEL_MID,
                           border_color=COLOR_CYAN, border_width=2, radius=12, alpha=220)
        l_txt = FONT_HUD.render("<< KIRI", True, COLOR_PANEL_DARK if left_active else COLOR_WHITE)
        screen.blit(l_txt, l_txt.get_rect(center=self.btn_left_rect.center))

        draw_rounded_panel(screen, self.btn_right_rect,
                           COLOR_CYAN if right_active else COLOR_PANEL_MID,
                           border_color=COLOR_CYAN, border_width=2, radius=12, alpha=220)
        r_txt = FONT_HUD.render("KANAN >>", True, COLOR_PANEL_DARK if right_active else COLOR_WHITE)
        screen.blit(r_txt, r_txt.get_rect(center=self.btn_right_rect.center))

        hint_txt = FONT_ACT.render("Geser jari di layar atau tekan tombol KIRI / KANAN", True, COLOR_MUTED)
        screen.blit(hint_txt, hint_txt.get_rect(center=(SCREEN_WIDTH // 2 + 15, SCREEN_HEIGHT - 39)))

        draw_rounded_panel(screen, self.btn_fire_rect,
                           COLOR_GOLD if fire_active else COLOR_DANGER,
                           border_color=COLOR_GOLD, border_width=2, radius=12, alpha=235)
        f_txt = FONT_HUD.render("TEMBAK!", True, COLOR_PANEL_DARK if fire_active else COLOR_WHITE)
        screen.blit(f_txt, f_txt.get_rect(center=self.btn_fire_rect.center))

        # --- PANEL HUD & SOAL DI BAGIAN ATAS LAYAR ---
        top_panel = pygame.Rect(15, 10, SCREEN_WIDTH - 30, 118)
        draw_rounded_panel(screen, top_panel, COLOR_PANEL_DARK, border_color=COLOR_INDIGO, border_width=2, radius=12, alpha=240)

        # Baris 1 HUD: Nama Pilot, Gelombang & Skor, 3 Nyawa
        name_txt = FONT_HUD.render(f"Pilot: {self.player_name}", True, COLOR_CYAN)
        screen.blit(name_txt, (top_panel.left + 16, top_panel.top + 10))

        stat_txt = FONT_HUD.render(f"Soal: {self.wave_idx + 1}/{len(self.active_waves)}   |   Skor: {self.score}", True, COLOR_GOLD)
        screen.blit(stat_txt, stat_txt.get_rect(center=(SCREEN_WIDTH // 2 + 10, top_panel.top + 20)))

        lives_lbl = FONT_HUD.render("Nyawa:", True, COLOR_WHITE)
        screen.blit(lives_lbl, (top_panel.right - 175, top_panel.top + 10))
        for i in range(self.max_lives):
            draw_heart(screen, top_panel.right - 95 + i * 32, top_panel.top + 19, 20, active=(i < self.lives))

        # Baris 2 HUD: Label Babak Recount Text
        act_txt = FONT_ACT.render(wave["act"], True, COLOR_CYAN)
        screen.blit(act_txt, (top_panel.left + 16, top_panel.top + 38))

        # Baris 3 HUD: Soal yang harus ditembak jawabannya
        q_rect = pygame.Rect(top_panel.left + 16, top_panel.top + 60, top_panel.width - 32, 52)
        draw_wrapped_text(screen, f"{self.wave_idx + 1}. {wave['question']}", FONT_QUESTION, COLOR_WHITE, q_rect, line_spacing=3)

        # --- NOTIFIKASI SAAT JAWABAN BENAR ---
        if self.state == "FEEDBACK_CORRECT":
            banner = pygame.Rect(210, 240, 480, 120)
            draw_rounded_panel(screen, banner, COLOR_SUCCESS_BG, border_color=COLOR_SUCCESS, border_width=3, radius=16, alpha=245)
            t1 = FONT_TITLE.render("TARGET HANCUR! +10", True, COLOR_SUCCESS)
            t2 = FONT_SUBTITLE.render("Jawaban Benar! Bersiap ke gelombang berikutnya...", True, COLOR_WHITE)
            screen.blit(t1, t1.get_rect(center=(SCREEN_WIDTH // 2, 282)))
            screen.blit(t2, t2.get_rect(center=(SCREEN_WIDTH // 2, 326)))

            if pygame.time.get_ticks() - self.feedback_timer >= 1100:
                self.advance_wave()

        # --- KOTAK UMPAN BALIK MERAH SAAT SALAH ---
        continue_btn = None
        if self.state == "FEEDBACK_WRONG":
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 165))
            screen.blit(overlay, (0, 0))

            fb_rect = pygame.Rect(140, 155, 620, 290)
            draw_rounded_panel(screen, fb_rect, COLOR_DANGER_BG, border_color=COLOR_DANGER, border_width=3, radius=16, alpha=250)

            err_title = FONT_TITLE.render("TEMBAKAN MELESET! (-1 Nyawa)", True, (254, 205, 211))
            screen.blit(err_title, err_title.get_rect(center=(SCREEN_WIDTH // 2, 200)))
            pygame.draw.line(screen, COLOR_DANGER, (175, 230), (725, 230), 2)

            exp_rect = pygame.Rect(175, 244, 550, 120)
            draw_wrapped_text(screen, self.feedback_reason, FONT_FEEDBACK, COLOR_WHITE, exp_rect, line_spacing=5)

            continue_btn = pygame.Rect(330, 378, 240, 48)
            draw_button(screen, continue_btn, "Lanjut Terbang", FONT_BTN, mouse_pos,
                        base_color=COLOR_DANGER, hover_color=(190, 18, 60), border_color=(253, 164, 175))

        return continue_btn

    # -------------------------------------------------------------------------
    # RENDER LAYAR AKHIR (VICTORY / GAME OVER)
    # -------------------------------------------------------------------------
    def draw_end_screen(self, mouse_pos):
        screen.blit(BG_MENU, (0, 0))
        for star in self.stars:
            star.draw(screen)

        box = pygame.Rect(140, 75, 620, 450)
        b_col = COLOR_GOLD if self.is_victory else COLOR_DANGER
        draw_rounded_panel(screen, box, COLOR_PANEL_DARK, border_color=b_col, border_width=3, radius=18, alpha=240)

        if self.is_victory:
            h_txt = "MISSION ACCOMPLISHED!"
            h_col = COLOR_GOLD
            d_txt = "Luar biasa! Kamu berhasil mengamankan seluruh garis waktu Profesor Arka."
        else:
            h_txt = "GAME OVER! PESAWAT RUSAK"
            h_col = COLOR_DANGER
            d_txt = "Jangan menyerah! Pelajari kembali aturan tenses dan coba terbang lagi."

        t_surf = FONT_TITLE.render(h_txt, True, h_col)
        screen.blit(t_surf, t_surf.get_rect(center=(SCREEN_WIDTH // 2, 132)))

        d_surf = FONT_SUBTITLE.render(d_txt, True, COLOR_LIGHT_GRAY)
        screen.blit(d_surf, d_surf.get_rect(center=(SCREEN_WIDTH // 2, 174)))

        sum_rect = pygame.Rect(190, 205, 520, 205)
        draw_rounded_panel(screen, sum_rect, COLOR_PANEL_MID, border_color=(71, 85, 105), border_width=2, radius=12, alpha=245)

        base_max = len(self.active_waves) * 10
        grade_text, grade_col = get_grade_info(self.score, base_max)

        screen.blit(FONT_HUD.render(f"Nama Pilot          :  {self.player_name}", True, COLOR_WHITE), (215, 228))
        screen.blit(FONT_HUD.render(f"Skor Akhir           :  {self.score} Poin (Target Utama: {base_max})", True, COLOR_GOLD), (215, 270))
        screen.blit(FONT_HUD.render(f"Sisa Nyawa          :  {max(0, self.lives)} Hati", True, COLOR_CYAN), (215, 312))
        screen.blit(FONT_HUD.render(f"Predikat Nilai      :  {grade_text}", True, grade_col), (215, 354))

        replay_btn = pygame.Rect(300, 440, 300, 52)
        draw_button(screen, replay_btn, "Main Lagi", FONT_BTN, mouse_pos,
                    base_color=COLOR_INDIGO, hover_color=COLOR_INDIGO_HOVER, border_color=COLOR_CYAN)

        return replay_btn

    # -------------------------------------------------------------------------
    # LOOP UTAMA GAME
    # -------------------------------------------------------------------------
    def run(self):
        running = True
        input_rect = pygame.Rect(0, 0, 0, 0)
        start_btn = pygame.Rect(0, 0, 0, 0)
        continue_btn = None
        replay_btn = pygame.Rect(0, 0, 0, 0)

        while running:
            self.tick += 1
            mouse_pos = pygame.mouse.get_pos()

            # Update bintang & partikel di semua layar
            for star in self.stars:
                star.update()
            for p in self.particles[:]:
                p.update()
                if p.life <= 0:
                    self.particles.remove(p)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if self.state == "MENU":
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self.input_active = input_rect.collidepoint(event.pos)
                        if start_btn.collidepoint(event.pos):
                            if self.player_name.strip():
                                self.player_name = self.player_name.strip()
                                self.name_warning = False
                                self.reset_game()
                                self.state = "PLAYING"
                            else:
                                self.name_warning = True

                    elif event.type == pygame.KEYDOWN and self.input_active:
                        if event.key == pygame.K_RETURN:
                            if self.player_name.strip():
                                self.player_name = self.player_name.strip()
                                self.name_warning = False
                                self.reset_game()
                                self.state = "PLAYING"
                            else:
                                self.name_warning = True
                        elif event.key == pygame.K_BACKSPACE:
                            self.player_name = self.player_name[:-1]
                        else:
                            if len(self.player_name) < 22 and event.unicode.isprintable():
                                self.player_name += event.unicode
                                self.name_warning = False

                elif self.state == "PLAYING":
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        # Cek apakah menyentuh tombol kontrol virtual HP
                        if self.btn_fire_rect.collidepoint(event.pos):
                            self.fire_laser()
                        elif not (self.btn_left_rect.collidepoint(event.pos) or self.btn_right_rect.collidepoint(event.pos)):
                            # Sentuh di area arena -> aktifkan mode geser jari (drag) & tembak otomatis
                            self.is_dragging_ship = True
                            self.fire_laser()
                    elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                        self.is_dragging_ship = False

                elif self.state == "FEEDBACK_WRONG":
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if continue_btn and continue_btn.collidepoint(event.pos):
                            self.advance_wave()
                    elif event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.advance_wave()

                elif self.state == "END":
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if replay_btn.collidepoint(event.pos):
                            self.reset_game()
                            self.state = "MENU"

            if self.state == "PLAYING":
                self.update_gameplay()

            if self.state == "MENU":
                input_rect, start_btn = self.draw_menu(mouse_pos)
            elif self.state in ("PLAYING", "FEEDBACK_CORRECT", "FEEDBACK_WRONG"):
                continue_btn = self.draw_gameplay(mouse_pos)
            elif self.state == "END":
                replay_btn = self.draw_end_screen(mouse_pos)

            pygame.display.flip()
            clock.tick(FPS)

        pygame.quit()
        sys.exit()


# =============================================================================
# 8. ENTRY POINT PROGRAM
# =============================================================================
if __name__ == "__main__":
    game = TimeTravelShooterGame()
    game.run()