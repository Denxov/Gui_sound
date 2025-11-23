import pygame
import sys
import random
import math

# Инициализация Pygame
pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2)  # Стеро звук

# Константы
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Цвета в 8-битной палитре
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_GREY = (40, 40, 40)
LIGHT_GREY = (120, 120, 120)
RED = (228, 0, 88)
GREEN = (0, 228, 54)
BLUE = (0, 120, 248)
YELLOW = (248, 216, 0)
PURPLE = (152, 0, 200)
CYAN = (0, 200, 248)

# Создание экрана
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("8-Bit Animated GUI with Sound")
clock = pygame.time.Clock()


# Класс для управления звуками
class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.load_sounds()

    def load_sounds(self):
        try:
            # Создаем простые 8-битные звуки
            self.create_beep_sound("click", 800, 0.1)
            self.create_beep_sound("hover", 600, 0.08)
            self.create_chord_sound("add", [800, 1000, 1200], 0.3)
            self.create_sweep_sound("transition", 400, 800, 0.4)
            self.create_beep_sound("error", 300, 0.3)

            print("Sounds loaded successfully!")
        except Exception as e:
            print(f"Sound initialization error: {e}")
            # Создаем простые звуки без numpy
            self.create_simple_sounds()

    def create_simple_sounds(self):
        """Создает простые звуки без использования numpy"""
        try:
            # Click sound
            click_sound = pygame.mixer.Sound(buffer=bytes([128] * 2205))  # 0.1 sec
            self.sounds["click"] = click_sound

            # Hover sound
            hover_sound = pygame.mixer.Sound(buffer=bytes([128] * 1764))  # 0.08 sec
            self.sounds["hover"] = hover_sound

            # Add sound
            add_sound = pygame.mixer.Sound(buffer=bytes([128] * 6615))  # 0.3 sec
            self.sounds["add"] = add_sound

            # Transition sound
            trans_sound = pygame.mixer.Sound(buffer=bytes([128] * 8820))  # 0.4 sec
            self.sounds["transition"] = trans_sound

            # Error sound
            error_sound = pygame.mixer.Sound(buffer=bytes([128] * 6615))  # 0.3 sec
            self.sounds["error"] = error_sound

            print("Simple sounds created successfully!")
        except:
            print("Failed to create even simple sounds")
            # Создаем абсолютные заглушки
            self.sounds = {
                "click": None, "hover": None, "add": None,
                "transition": None, "error": None
            }

    def create_beep_sound(self, name, frequency, duration):
        """Создает простой бип-звук"""
        try:
            import numpy as np

            sample_rate = 22050
            length = int(duration * sample_rate)

            # Создаем массив сэмплов
            t = np.linspace(0, duration, length, False)
            wave = 0.5 * np.sin(2 * np.pi * frequency * t)

            # Применяем огибающую для избежания кликов
            envelope = self.create_envelope(length, 0.1, 0.2, 0.3)
            wave = wave * envelope

            # Конвертируем в правильный формат для Pygame (стерео)
            wave = (wave * 32767).astype(np.int16)
            stereo_wave = np.column_stack((wave, wave))  # Создаем стерео

            sound = pygame.sndarray.make_sound(stereo_wave)
            self.sounds[name] = sound

        except ImportError:
            print("NumPy not available, using simple sounds")
            self.create_simple_sounds()

    def create_chord_sound(self, name, frequencies, duration):
        """Создает аккорд"""
        try:
            import numpy as np

            sample_rate = 22050
            length = int(duration * sample_rate)
            t = np.linspace(0, duration, length, False)

            # Смешиваем несколько частот
            wave = np.zeros(length)
            for freq in frequencies:
                wave += 0.3 * np.sin(2 * np.pi * freq * t)

            # Нормализуем и применяем огибающую
            wave = np.clip(wave, -1, 1)
            envelope = self.create_envelope(length, 0.1, 0.3, 0.4)
            wave = wave * envelope

            wave = (wave * 32767).astype(np.int16)
            stereo_wave = np.column_stack((wave, wave))
            sound = pygame.sndarray.make_sound(stereo_wave)
            self.sounds[name] = sound

        except ImportError:
            self.create_simple_sounds()

    def create_sweep_sound(self, name, start_freq, end_freq, duration):
        """Создает звук с изменяющейся частотой"""
        try:
            import numpy as np

            sample_rate = 22050
            length = int(duration * sample_rate)
            t = np.linspace(0, duration, length, False)

            # Линейно изменяем частоту
            frequencies = np.linspace(start_freq, end_freq, length)
            phase = 2 * np.pi * np.cumsum(frequencies) / sample_rate
            wave = 0.5 * np.sin(phase)

            envelope = self.create_envelope(length, 0.1, 0.2, 0.3)
            wave = wave * envelope

            wave = (wave * 32767).astype(np.int16)
            stereo_wave = np.column_stack((wave, wave))
            sound = pygame.sndarray.make_sound(stereo_wave)
            self.sounds[name] = sound

        except ImportError:
            self.create_simple_sounds()

    def create_envelope(self, length, attack_ratio, decay_ratio, release_ratio):
        """Создает ADSR-огибающую"""
        import numpy as np

        envelope = np.ones(length)
        attack = int(length * attack_ratio)
        decay = int(length * decay_ratio)
        release = int(length * release_ratio)
        sustain = length - attack - decay - release

        # Attack
        for i in range(attack):
            envelope[i] = i / attack

        # Decay
        for i in range(attack, attack + decay):
            envelope[i] = 1.0 - 0.3 * (i - attack) / decay

        # Sustain (уже 0.7)

        # Release
        for i in range(length - release, length):
            envelope[i] = envelope[length - release - 1] * (length - i) / release

        return envelope

    def play(self, sound_name):
        """Воспроизводит звук по имени"""
        if sound_name in self.sounds and self.sounds[sound_name] is not None:
            try:
                self.sounds[sound_name].play()
            except:
                pass  # Игнорируем ошибки воспроизведения
        else:
            # Просто логируем для отладки
            print(f"Sound '{sound_name}' not available")

    def set_volume(self, volume):
        """Устанавливает громкость всех звуков"""
        for sound in self.sounds.values():
            if sound is not None:
                sound.set_volume(volume)


# Шрифт в 8-битном стиле
class PixelFont:
    def __init__(self):
        self.chars = {
            'A': ['0110', '1001', '1111', '1001', '1001'],
            'B': ['1110', '1001', '1110', '1001', '1110'],
            'C': ['0110', '1001', '1000', '1001', '0110'],
            'D': ['1110', '1001', '1001', '1001', '1110'],
            'E': ['1111', '1000', '1110', '1000', '1111'],
            'F': ['1111', '1000', '1110', '1000', '1000'],
            'G': ['0111', '1000', '1011', '1001', '0110'],
            'H': ['1001', '1001', '1111', '1001', '1001'],
            'I': ['111', '010', '010', '010', '111'],
            'L': ['100', '100', '100', '100', '111'],
            'M': ['10001', '11011', '10101', '10001', '10001'],
            'N': ['1001', '1101', '1011', '1001', '1001'],
            'O': ['0110', '1001', '1001', '1001', '0110'],
            'P': ['1110', '1001', '1110', '1000', '1000'],
            'R': ['1110', '1001', '1110', '1010', '1001'],
            'S': ['0111', '1000', '0110', '0001', '1110'],
            'T': ['11111', '00100', '00100', '00100', '00100'],
            'U': ['1001', '1001', '1001', '1001', '0110'],
            'X': ['10001', '01010', '00100', '01010', '10001'],
            '+': ['000', '010', '111', '010', '000'],
            '-': ['000', '000', '111', '000', '000'],
            ' ': ['0', '0', '0', '0', '0'],
            '0': ['0110', '1001', '1001', '1001', '0110'],
            '1': ['010', '110', '010', '010', '111'],
            '2': ['0110', '1001', '0010', '0100', '1111'],
            '3': ['1110', '0001', '0110', '0001', '1110'],
            '4': ['1001', '1001', '1111', '0001', '0001'],
            '5': ['1111', '1000', '1110', '0001', '1110'],
            '6': ['0111', '1000', '1110', '1001', '0110'],
            '7': ['1111', '0001', '0010', '0100', '0100'],
            '8': ['0110', '1001', '0110', '1001', '0110'],
            '9': ['0110', '1001', '0111', '0001', '1110'],
            ':': ['0', '1', '0', '1', '0']
        }

    def draw_text(self, surface, text, x, y, color=WHITE, scale=2):
        for char in text:
            if char.upper() in self.chars:
                pattern = self.chars[char.upper()]
                for row, line in enumerate(pattern):
                    for col, pixel in enumerate(line):
                        if pixel == '1':
                            rect = pygame.Rect(x + col * scale, y + row * scale, scale, scale)
                            pygame.draw.rect(surface, color, rect)
                x += (len(pattern[0]) + 1) * scale

    def get_text_width(self, text, scale=2):
        width = 0
        for char in text:
            if char.upper() in self.chars:
                pattern = self.chars[char.upper()]
                width += (len(pattern[0]) + 1) * scale
        return width


# Система анимаций переходов (с звуком)
class TransitionSystem:
    def __init__(self, sound_manager):
        self.sound_manager = sound_manager
        self.transition_type = None
        self.progress = 0
        self.duration = 30
        self.active = False
        self.sound_played = False

    def start_transition(self, transition_type):
        self.transition_type = transition_type
        self.progress = 0
        self.active = True
        self.sound_played = False

    def update(self):
        if self.active:
            self.progress += 1

            # Проигрываем звук перехода в начале
            if not self.sound_played and self.progress > 2:
                self.sound_manager.play("transition")
                self.sound_played = True

            if self.progress >= self.duration:
                self.active = False
                return True
        return False

    def draw(self, surface, current_screen, next_screen=None):
        if not self.active:
            return

        progress_ratio = self.progress / self.duration

        if self.transition_type == "fade":
            self._fade_transition(surface, current_screen, next_screen, progress_ratio)
        elif self.transition_type == "slide_right":
            self._slide_transition(surface, current_screen, next_screen, progress_ratio, "right")
        elif self.transition_type == "slide_left":
            self._slide_transition(surface, current_screen, next_screen, progress_ratio, "left")
        elif self.transition_type == "pixelate":
            self._pixelate_transition(surface, current_screen, next_screen, progress_ratio)
        elif self.transition_type == "wipe":
            self._wipe_transition(surface, current_screen, next_screen, progress_ratio)

    def _fade_transition(self, surface, current_screen, next_screen, progress):
        if progress < 0.5:
            current_screen.draw(surface)
            fade_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            fade_surf.fill(BLACK)
            fade_surf.set_alpha(int(510 * progress))
            surface.blit(fade_surf, (0, 0))
        else:
            next_screen.draw(surface)
            fade_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            fade_surf.fill(BLACK)
            fade_surf.set_alpha(int(510 * (1 - progress)))
            surface.blit(fade_surf, (0, 0))

    def _slide_transition(self, surface, current_screen, next_screen, progress, direction):
        offset = int(SCREEN_WIDTH * progress)

        if direction == "right":
            current_screen.draw(surface, -offset, 0)
            next_screen.draw(surface, SCREEN_WIDTH - offset, 0)
        else:
            current_screen.draw(surface, offset, 0)
            next_screen.draw(surface, offset - SCREEN_WIDTH, 0)

    def _pixelate_transition(self, surface, current_screen, next_screen, progress):
        current_screen.draw(surface)
        next_screen_temp = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        next_screen.draw(next_screen_temp)

        block_size = max(1, int(20 * (1 - progress)))
        for y in range(0, SCREEN_HEIGHT, block_size):
            for x in range(0, SCREEN_WIDTH, block_size):
                if random.random() < progress:
                    area = pygame.Rect(x, y, block_size, block_size)
                    pixel_color = next_screen_temp.get_at((x, y))
                    pygame.draw.rect(surface, pixel_color, area)

    def _wipe_transition(self, surface, current_screen, next_screen, progress):
        next_screen.draw(surface)

        wipe_pos = int(SCREEN_WIDTH * progress)
        for y in range(0, SCREEN_HEIGHT, 4):
            wave_offset = int(math.sin(y * 0.1) * 10)
            wipe_x = wipe_pos + wave_offset
            if wipe_x > 0:
                current_screen.draw_partial(surface, 0, y, wipe_x, 4)


# Базовый класс для экранов
class BaseScreen:
    def __init__(self, screen_surface, sound_manager):
        self.screen = screen_surface
        self.font = PixelFont()
        self.sound_manager = sound_manager
        self.last_hovered_button = None

    def draw(self, surface=None, offset_x=0, offset_y=0):
        pass

    def draw_partial(self, surface, x, y, width, height):
        temp_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.draw(temp_surface)
        area = pygame.Rect(x, y, width, height)
        surface.blit(temp_surface, (x, y), area)

    def update(self):
        pass

    def handle_events(self, event):
        pass


# Главный экран
class MainScreen(BaseScreen):
    def __init__(self, screen_surface, sound_manager):
        super().__init__(screen_surface, sound_manager)
        self.buttons = []
        self.bars = []
        self.button_radius = 35
        self.bar_height = 30
        self.bar_spacing = 10
        self.max_bars = 6
        self.create_elements()

    def create_elements(self):
        start_x = 100
        start_y = 60
        button_data = [("MN", BLUE), ("PL", GREEN), ("OP", PURPLE), ("ST", YELLOW), ("+", RED)]

        for i, (text, color) in enumerate(button_data):
            x = start_x + i * (self.button_radius * 2 + 20)
            self.buttons.append({
                'x': x, 'y': start_y, 'radius': self.button_radius,
                'text': text, 'color': color, 'hover': False
            })

        bar_colors = [GREEN, BLUE, YELLOW]
        for i in range(3):
            self.bars.append({
                'x': 50, 'y': 150 + i * (self.bar_height + self.bar_spacing),
                'width': 700, 'height': self.bar_height,
                'color': bar_colors[i % len(bar_colors)],
                'value': random.randint(20, 80), 'max_value': 100,
                'label': f"BAR{i + 1}"
            })

    def update(self):
        # Проверяем наведение на кнопки для звука hover
        mouse_pos = pygame.mouse.get_pos()
        hovered_button = None

        for button in self.buttons:
            distance = math.sqrt((mouse_pos[0] - button['x']) ** 2 + (mouse_pos[1] - button['y']) ** 2)
            is_hovered = distance <= button['radius']

            # Проигрываем звук при наведении
            if is_hovered and not button['hover'] and self.last_hovered_button != button:
                self.sound_manager.play("hover")

            button['hover'] = is_hovered
            if is_hovered:
                hovered_button = button

        self.last_hovered_button = hovered_button

        # Авто-обновление баров
        for bar in self.bars:
            if random.random() < 0.02:
                change = random.randint(-5, 5)
                bar['value'] = max(0, min(100, bar['value'] + change))

    def add_bar(self):
        if len(self.bars) < self.max_bars:
            self.sound_manager.play("add")
            bar_colors = [GREEN, BLUE, YELLOW, RED, CYAN, PURPLE]
            new_index = len(self.bars)
            self.bars.append({
                'x': 50, 'y': 150 + new_index * (self.bar_height + self.bar_spacing),
                'width': 700, 'height': self.bar_height,
                'color': bar_colors[new_index % len(bar_colors)],
                'value': 0, 'max_value': 100,
                'label': f"BAR{new_index + 1}"
            })

            # Анимация заполнения
            for i in range(0, random.randint(40, 90), 5):
                self.bars[-1]['value'] = i
                self.draw()
                pygame.display.flip()
                pygame.time.delay(30)
        else:
            self.sound_manager.play("error")

    def draw(self, surface=None, offset_x=0, offset_y=0):
        target_surface = surface or self.screen

        # Фон
        self.draw_background(target_surface, offset_x, offset_y)

        # Кнопки
        for button in self.buttons:
            self.draw_button(target_surface, button, offset_x, offset_y)

        # Бары
        for bar in self.bars:
            self.draw_bar(target_surface, bar, offset_x, offset_y)

        # Текст
        title_x = SCREEN_WIDTH // 2 - self.font.get_text_width("MAIN SCREEN") // 2 + offset_x
        self.font.draw_text(target_surface, "MAIN SCREEN", title_x, 20 + offset_y, YELLOW, 3)

        info_x = SCREEN_WIDTH - 150 + offset_x
        info_y = SCREEN_HEIGHT - 40 + offset_y
        self.font.draw_text(target_surface, f"BARS: {len(self.bars)}/{self.max_bars}", info_x, info_y, CYAN)

    def draw_background(self, surface, offset_x, offset_y):
        for y in range(0, SCREEN_HEIGHT, 20):
            for x in range(0, SCREEN_WIDTH, 20):
                color = DARK_GREY if (x // 20 + y // 20) % 2 == 0 else LIGHT_GREY
                pygame.draw.rect(surface, color, (x + offset_x, y + offset_y, 20, 20))

        panel_rect = pygame.Rect(30 + offset_x, 110 + offset_y, SCREEN_WIDTH - 60, SCREEN_HEIGHT - 140)
        pygame.draw.rect(surface, BLACK, panel_rect)
        pygame.draw.rect(surface, WHITE, panel_rect, 3)

    def draw_button(self, surface, button, offset_x, offset_y):
        x, y = button['x'] + offset_x, button['y'] + offset_y
        color = CYAN if button['hover'] else button['color']

        pygame.draw.circle(surface, color, (x, y), button['radius'])
        pygame.draw.circle(surface, WHITE, (x, y), button['radius'], 2)

        if button['text'] == "+":
            plus_size = button['radius'] // 2
            pygame.draw.rect(surface, BLACK, (x - plus_size // 2, y - 2, plus_size, 4))
            pygame.draw.rect(surface, BLACK, (x - 2, y - plus_size // 2, 4, plus_size))
        else:
            text_x = x - self.font.get_text_width(button['text']) // 2
            text_y = y - 8
            self.font.draw_text(surface, button['text'], text_x, text_y, BLACK)

    def draw_bar(self, surface, bar, offset_x, offset_y):
        x, y = bar['x'] + offset_x, bar['y'] + offset_y

        pygame.draw.rect(surface, DARK_GREY, (x, y, bar['width'], bar['height']))

        fill_width = max(0, int((bar['width'] - 4) * (bar['value'] / bar['max_value'])))
        pygame.draw.rect(surface, bar['color'], (x + 2, y + 2, fill_width, bar['height'] - 4))

        pygame.draw.rect(surface, WHITE, (x, y, bar['width'], bar['height']), 2)

        text_x = x + 10
        text_y = y + (bar['height'] - 16) // 2
        self.font.draw_text(surface, f"{bar['label']} {int(bar['value'])}%", text_x, text_y, WHITE)


# Экран настроек и статистики
class SettingsScreen(BaseScreen):
    def __init__(self, screen_surface, sound_manager):
        super().__init__(screen_surface, sound_manager)
        self.options = [
            {"label": "MUSIC", "value": 80},
            {"label": "SOUND", "value": 60},
            {"label": "BRIGHTNESS", "value": 90}
        ]

    def draw(self, surface=None, offset_x=0, offset_y=0):
        target_surface = surface or self.screen

        for y in range(0, SCREEN_HEIGHT, 20):
            for x in range(0, SCREEN_WIDTH, 20):
                color = DARK_GREY if (x // 20 + y // 20) % 2 == 0 else PURPLE
                pygame.draw.rect(target_surface, color, (x + offset_x, y + offset_y, 20, 20))

        panel_rect = pygame.Rect(50 + offset_x, 50 + offset_y, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 100)
        pygame.draw.rect(target_surface, BLACK, panel_rect)
        pygame.draw.rect(target_surface, WHITE, panel_rect, 3)

        title_x = SCREEN_WIDTH // 2 - self.font.get_text_width("SETTINGS") // 2 + offset_x
        self.font.draw_text(target_surface, "SETTINGS", title_x, 70 + offset_y, CYAN, 3)

        for i, option in enumerate(self.options):
            y_pos = 150 + i * 80 + offset_y
            x_pos = 100 + offset_x

            self.font.draw_text(target_surface, option["label"], x_pos, y_pos, WHITE, 2)

            bar_width = 400
            bar_height = 25
            bar_x = x_pos + 200
            bar_y = y_pos

            pygame.draw.rect(target_surface, DARK_GREY, (bar_x, bar_y, bar_width, bar_height))
            fill_width = int(bar_width * (option["value"] / 100))
            pygame.draw.rect(target_surface, GREEN, (bar_x, bar_y, fill_width, bar_height))
            pygame.draw.rect(target_surface, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)

            value_text = f"{option['value']}%"
            value_x = bar_x + bar_width + 20
            self.font.draw_text(target_surface, value_text, value_x, y_pos, YELLOW)


class StatsScreen(BaseScreen):
    def __init__(self, screen_surface, sound_manager):
        super().__init__(screen_surface, sound_manager)
        self.stats = [
            {"label": "PLAY TIME", "value": "02:30:15"},
            {"label": "SCORE", "value": "15420"},
            {"label": "LEVEL", "value": "8"},
            {"label": "ITEMS", "value": "23/50"}
        ]

    def draw(self, surface=None, offset_x=0, offset_y=0):
        target_surface = surface or self.screen

        for y in range(0, SCREEN_HEIGHT, 20):
            for x in range(0, SCREEN_WIDTH, 20):
                color = DARK_GREY if (x // 20 + y // 20) % 2 == 0 else BLUE
                pygame.draw.rect(target_surface, color, (x + offset_x, y + offset_y, 20, 20))

        panel_rect = pygame.Rect(50 + offset_x, 50 + offset_y, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 100)
        pygame.draw.rect(target_surface, BLACK, panel_rect)
        pygame.draw.rect(target_surface, WHITE, panel_rect, 3)

        title_x = SCREEN_WIDTH // 2 - self.font.get_text_width("STATISTICS") // 2 + offset_x
        self.font.draw_text(target_surface, "STATISTICS", title_x, 70 + offset_y, YELLOW, 3)

        for i, stat in enumerate(self.stats):
            y_pos = 150 + i * 60 + offset_y
            x_pos = 150 + offset_x

            self.font.draw_text(target_surface, stat["label"], x_pos, y_pos, WHITE, 2)

            value_x = x_pos + 250
            self.font.draw_text(target_surface, stat["value"], value_x, y_pos, GREEN, 2)


# Основной класс игры с звуками
class AnimatedGUI:
    def __init__(self, screen):
        self.screen = screen
        self.sound_manager = SoundManager()
        self.sound_manager.set_volume(0.3)

        self.current_screen = "main"
        self.next_screen = None
        self.transition = TransitionSystem(self.sound_manager)

        # Создаем экраны
        self.screens = {
            "main": MainScreen(screen, self.sound_manager),
            "settings": SettingsScreen(screen, self.sound_manager),
            "stats": StatsScreen(screen, self.sound_manager)
        }

        # Создаем кнопки навигации
        self.nav_buttons = [
            {"rect": pygame.Rect(20, SCREEN_HEIGHT - 50, 120, 30), "text": "MAIN", "target": "main", "hover": False},
            {"rect": pygame.Rect(160, SCREEN_HEIGHT - 50, 120, 30), "text": "SETTINGS", "target": "settings",
             "hover": False},
            {"rect": pygame.Rect(300, SCREEN_HEIGHT - 50, 120, 30), "text": "STATS", "target": "stats", "hover": False}
        ]
        self.last_hovered_nav = None

    def switch_screen(self, new_screen, transition_type="fade"):
        if not self.transition.active and self.current_screen != new_screen:
            self.sound_manager.play("click")
            self.next_screen = new_screen
            self.transition.start_transition(transition_type)

    def update(self):
        # Обновляем наведение на кнопки навигации
        mouse_pos = pygame.mouse.get_pos()
        hovered_nav = None

        for button in self.nav_buttons:
            button["hover"] = button["rect"].collidepoint(mouse_pos)
            if button["hover"]:
                hovered_nav = button

        # Проигрываем звук при наведении на кнопки навигации
        if hovered_nav and hovered_nav != self.last_hovered_nav:
            self.sound_manager.play("hover")

        self.last_hovered_nav = hovered_nav

        # Обновляем переход
        if self.transition.update():
            self.current_screen = self.next_screen
            self.next_screen = None

        # Обновляем текущий экран
        self.screens[self.current_screen].update()

    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Проверяем кнопки навигации
            for button in self.nav_buttons:
                if button["rect"].collidepoint(event.pos):
                    self.sound_manager.play("click")
                    transition_types = ["fade", "slide_right", "slide_left", "pixelate", "wipe"]
                    self.switch_screen(button["target"], random.choice(transition_types))
                    return

            # Обрабатываем клики на текущем экране
            if self.current_screen == "main":
                mouse_pos = pygame.mouse.get_pos()
                for button in self.screens["main"].buttons:
                    distance = math.sqrt((mouse_pos[0] - button['x']) ** 2 + (mouse_pos[1] - button['y']) ** 2)
                    if distance <= button['radius']:
                        self.sound_manager.play("click")
                        if button['text'] == "+":
                            self.screens["main"].add_bar()
                        elif button['text'] == "OP":
                            self.switch_screen("settings", "slide_right")
                        elif button['text'] == "ST":
                            self.switch_screen("stats", "slide_left")
                        elif button['text'] == "PL":
                            self.sound_manager.play("add")

    def draw_navigation(self):
        for button in self.nav_buttons:
            color = CYAN if button["target"] == self.current_screen else (GREEN if button["hover"] else BLUE)
            pygame.draw.rect(self.screen, color, button["rect"])
            pygame.draw.rect(self.screen, WHITE, button["rect"], 2)

            text_x = button["rect"].centerx - self.screens["main"].font.get_text_width(button["text"]) // 2
            text_y = button["rect"].centery - 8
            self.screens["main"].font.draw_text(self.screen, button["text"], text_x, text_y, BLACK)

    def draw(self):
        self.screen.fill(BLACK)

        if self.transition.active and self.next_screen:
            self.transition.draw(
                self.screen,
                self.screens[self.current_screen],
                self.screens[self.next_screen]
            )
        else:
            self.screens[self.current_screen].draw()

        self.draw_navigation()


# Основной игровой цикл
def main():
    gui = AnimatedGUI(screen)
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            gui.handle_events(event)

        gui.update()
        gui.draw()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()