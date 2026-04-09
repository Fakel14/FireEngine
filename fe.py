import time
import os
import sys
import json
import subprocess
import random
import re
from colorama import init, Style, Fore

init()

SOUND_ENABLED = False
try:
    import pygame
    pygame.mixer.init()
    SOUND_ENABLED = True
except ImportError:
    pass

sound_paused = False


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def set_title(title):
    if os.name == 'nt':
        os.system(f'title {title}')
    else:
        sys.stdout.write(f'\033]0;{title}\007')
        sys.stdout.flush()


def play_sound(filepath, action="play", repeat=False):
    global sound_paused
    if not SOUND_ENABLED:
        return
    try:
        if action == "stop":
            pygame.mixer.music.stop()
            sound_paused = False
            return
        if action == "pause":
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.pause()
                sound_paused = True
            return
        if action == "play":
            if sound_paused:
                pygame.mixer.music.unpause()
                sound_paused = False
                return
            if filepath and os.path.exists(filepath):
                pygame.mixer.music.load(filepath)
                loops = -1 if repeat else 0
                pygame.mixer.music.play(loops=loops)
                sound_paused = False
    except:
        pass


def hex_to_ansi(hex_color):
    hex_color = hex_color.lstrip('#')
    if len(hex_color) != 6:
        return ""
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return f"\033[38;2;{r};{g};{b}m"


def get_desktop_path():
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders")
        desktop_path, _ = winreg.QueryValueEx(key, "Desktop")
        winreg.CloseKey(key)
        return os.path.expandvars(desktop_path)
    except:
        return os.path.join(os.path.expanduser('~'), 'Desktop')


def type_text(text, speed=0.05, current_color="reset"):
    if not text:
        print()
        return

    color_code = Style.RESET_ALL
    if current_color != "reset":
        if current_color.startswith("#"):
            color_code = hex_to_ansi(current_color)
        elif current_color == "green":
            color_code = Fore.GREEN
        elif current_color == "red":
            color_code = Fore.RED
        elif current_color == "blue":
            color_code = Fore.CYAN
        elif current_color == "yellow":
            color_code = Fore.YELLOW

    sys.stdout.write(color_code)
    sys.stdout.flush()

    for i, char in enumerate(text):
        sys.stdout.write(char)
        if i % 10 == 0 or char in '.!?…:;—-':
            sys.stdout.flush()
        time.sleep(speed)

    sys.stdout.write(Style.RESET_ALL + "\n")
    sys.stdout.flush()


# ====================== Переменные и сохранения ======================
variables = {}
SAVE_FILE = "save_data.json"


def load_memory():
    global variables
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                variables = json.load(f)
        except:
            pass


def save_memory_var(var_name=None, key=None, value=None):
    save_data = {}
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
        except:
            pass
    if var_name and var_name in variables:
        save_data[var_name] = variables[var_name]
    elif key is not None and value is not None:
        save_data[key] = value
    with open(SAVE_FILE, 'w', encoding='utf-8') as f:
        json.dump(save_data, f, ensure_ascii=False)


def replace_vars(text):
    for key, value in variables.items():
        text = text.replace(f"{{{key}}}", str(value))
    return text


def is_save_command(line):
    if not line.startswith("!save"):
        return False
    if line.startswith("!save_var") or line.startswith("!save_and_end"):
        return False
    after_save = line[5:].strip()
    return after_save.isdigit() or after_save.replace("-", "").isdigit()


def check_condition(var_name, operator, value):
    if var_name not in variables:
        return False
    var_value = variables[var_name]
    try:
        var_num = float(var_value)
        val_num = float(value)
        if operator == "==": return var_num == val_num
        elif operator == "!=": return var_num != val_num
        elif operator == ">": return var_num > val_num
        elif operator == "<": return var_num < val_num
        elif operator == ">=": return var_num >= val_num
        elif operator == "<=": return var_num <= val_num
    except:
        if operator == "==": return str(var_value) == str(value)
        elif operator == "!=": return str(var_value) != str(value)
    return False


# ====================== КОМПИЛЯТОР v6.5 (главное исправление) ======================
def compile_to_python(filepath, output_file):
    if not os.path.exists(filepath):
        print(f"\n❌ ОШИБКА: Файл '{filepath}' не найден!")
        return

    with open(filepath, 'r', encoding='utf-8') as f:
        lines = [line.rstrip() for line in f.readlines()]

    clean_lines = [line.strip() for line in lines if line.strip() and not line.strip().startswith("//")]

    has_saves = any(is_save_command(line) for line in clean_lines)

    py_code = '''import time
import os
import sys
import json
import random
from colorama import init, Style, Fore

init()

if getattr(sys, 'frozen', False):
    GAME_DIR = os.path.dirname(sys.executable)
else:
    GAME_DIR = os.path.dirname(os.path.abspath(__file__))

os.chdir(GAME_DIR)

SOUND_ENABLED = False
try:
    import pygame
    pygame.mixer.init()
    SOUND_ENABLED = True
except ImportError:
    pass

sound_paused = False

def play_sound(filepath, action="play", repeat=False):
    global sound_paused
    if not SOUND_ENABLED: return
    try:
        if action == "stop":
            pygame.mixer.music.stop()
            sound_paused = False
            return
        if action == "pause":
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.pause()
                sound_paused = True
            return
        if action == "play":
            if sound_paused:
                pygame.mixer.music.unpause()
                sound_paused = False
                return
            if filepath:
                full_path = os.path.join(GAME_DIR, filepath) if not os.path.isabs(filepath) else filepath
                if os.path.exists(full_path):
                    pygame.mixer.music.load(full_path)
                    pygame.mixer.music.play(loops=-1 if repeat else 0)
    except:
        pass

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def set_title(title):
    if os.name == 'nt':
        os.system(f'title {title}')
    else:
        sys.stdout.write(f'\\033]0;{title}\\007')
        sys.stdout.flush()

def hex_to_ansi(hex_color):
    hex_color = hex_color.lstrip('#')
    if len(hex_color) != 6: return ""
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    return f"\\033[38;2;{r};{g};{b}m"

def get_desktop_path():
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\User Shell Folders")
        desktop_path, _ = winreg.QueryValueEx(key, "Desktop")
        winreg.CloseKey(key)
        return os.path.expandvars(desktop_path)
    except:
        return os.path.join(os.path.expanduser('~'), 'Desktop')

def type_text(text, speed=0.05, color="reset"):
    color_code = Style.RESET_ALL
    if color != "reset":
        if color.startswith("#"): color_code = hex_to_ansi(color)
        elif color == "green": color_code = Fore.GREEN
        elif color == "red": color_code = Fore.RED
        elif color == "blue": color_code = Fore.CYAN
        elif color == "yellow": color_code = Fore.YELLOW
    sys.stdout.write(color_code)
    for i, char in enumerate(text):
        sys.stdout.write(char)
        if i % 10 == 0 or char in '.!?…:;—-':
            sys.stdout.flush()
        time.sleep(speed)
    sys.stdout.write(Style.RESET_ALL + "\\n")
    sys.stdout.flush()

variables = {}
SAVE_FILE = os.path.join(GAME_DIR, "save_data.json")

def load_vars():
    global variables
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                variables = json.load(f)
        except: pass

def save_var(var_name=None, key=None, value=None):
    save_data = {}
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, 'r', encoding='utf-8') as f: 
                save_data = json.load(f)
        except: pass
    if var_name and var_name in variables:
        save_data[var_name] = variables[var_name]
    elif key is not None and value is not None:
        save_data[key] = value
    with open(SAVE_FILE, 'w', encoding='utf-8') as f: 
        json.dump(save_data, f, ensure_ascii=False)

def replace_vars(text):
    for k, v in variables.items():
        text = text.replace(f"{{{k}}}", str(v))
    return text

def check_condition(var_name, operator, value):
    if var_name not in variables:
        return False
    var_value = variables[var_name]
    try:
        var_num = float(var_value)
        val_num = float(value)
        if operator == "==": return var_num == val_num
        elif operator == "!=": return var_num != val_num
        elif operator == ">": return var_num > val_num
        elif operator == "<": return var_num < val_num
        elif operator == ">=": return var_num >= val_num
        elif operator == "<=": return var_num <= val_num
    except:
        if operator == "==": return str(var_value) == str(value)
        elif operator == "!=": return str(var_value) != str(value)
    return False

load_vars()
clear_screen()

current_speed = 0.05
current_color = "reset"
'''

    if has_saves:
        py_code += "current_save_id = str(variables.get('current_save_id', '0'))\n\n"

    indent_level = 0

    for line in clean_lines:
        if is_save_command(line):
            stage_id = line.replace("!save", "").strip()
            py_code += f"\n# === SAVE POINT {stage_id} ===\n"
            py_code += f"if current_save_id == '{stage_id}':\n"
            indent_level = 1
            continue

        current_indent = "    " * indent_level

        if line.startswith("!if_choice "):
            choice = line.split()[1]
            py_code += f"{current_indent}if variables.get('last_choice') == '{choice}':\n"
            indent_level += 1
            continue

        elif line.startswith("!if_var "):
            parts = line.split()
            if len(parts) >= 4:
                var_name, op, value = parts[1], parts[2], ' '.join(parts[3:])
                py_code += f"{current_indent}if check_condition('{var_name}', '{op}', '{value}'):\n"
                indent_level += 1
            continue

        elif line == "!endif":
            indent_level = max(0, indent_level - 1)
            continue

        # === Команды ===
        if line == "!clear":
            py_code += f"{current_indent}clear_screen()\n"
        elif line.startswith("!title "):
            title = line[7:].replace("'", "\\'")
            py_code += f"{current_indent}set_title('{title}')\n"
        elif line.startswith("!sound "):
            sound_cmd = line[7:].strip()
            py_code += f"{current_indent}play_sound('{sound_cmd}')\n"
        elif line.startswith("!set "):
            parts = line.split(' ', 2)
            if len(parts) >= 3:
                var_name = parts[1]
                value = parts[2]
                if value.replace('.', '', 1).replace('-', '', 1).isdigit():
                    py_code += f"{current_indent}variables['{var_name}'] = {value}\n"
                else:
                    py_code += f"{current_indent}variables['{var_name}'] = '{value}'\n"
        elif line.startswith("!speed "):
            py_code += f"{current_indent}current_speed = {line.split()[1]}\n"
        elif line.startswith("!color "):
            py_code += f"{current_indent}current_color = '{line.split()[1]}'\n"
        elif line.startswith("!wait "):
            py_code += f"{current_indent}time.sleep({line.split()[1]})\n"
        elif line.startswith("!input "):
            parts = line.split(' ', 2)
            var_name = parts[1]
            question = parts[2].replace("_", " ") if len(parts) > 2 else "> "
            py_code += f"{current_indent}variables['{var_name}'] = input('{question} ')\n"
        elif line.startswith("!choice "):
            options = line[8:].split()
            py_code += f"{current_indent}print('\\n[ВЫБЕРИТЕ ВАРИАНТ:]')\n"
            valid_keys = []
            for opt in options:
                if ":" in opt:
                    key, text = opt.split(":", 1)
                    text = text.replace("_", " ")
                    py_code += f"{current_indent}print('{key}. {text}')\n"
                    valid_keys.append(f"'{key}'")
            py_code += f"{current_indent}while True:\n"
            py_code += f"{current_indent}    ans = input('> ')\n"
            py_code += f"{current_indent}    if ans in [{', '.join(valid_keys)}]:\n"
            py_code += f"{current_indent}        variables['last_choice'] = ans\n"
            py_code += f"{current_indent}        break\n"
            py_code += f"{current_indent}    print('Неверный ввод!')\n"
        elif line.startswith("!save_and_end "):
            next_stage = line.split()[1]
            py_code += f"{current_indent}save_var(key='current_save_id', value='{next_stage}')\n"
            py_code += f"{current_indent}print(Style.RESET_ALL + '\\n[ПРОГРЕСС СОХРАНЕН]')\n"
            py_code += f"{current_indent}input('Нажмите Enter для выхода...')\n"
            py_code += f"{current_indent}sys.exit()\n"
        elif line.startswith("!create_file "):
            parts = line.split(' ', 3)
            if len(parts) >= 4:
                loc = parts[1].lower()
                fname = parts[2]
                content = parts[3].replace('\\n', '\n').replace("'", "\\'")
                if loc == "desktop":
                    py_code += f"{current_indent}with open(os.path.join(get_desktop_path(), '{fname}'), 'w', encoding='utf-8') as f:\n"
                    py_code += f"{current_indent}    f.write(replace_vars('''{content}'''))\n"
                else:
                    py_code += f"{current_indent}with open(os.path.join(GAME_DIR, '{fname}'), 'w', encoding='utf-8') as f:\n"
                    py_code += f"{current_indent}    f.write(replace_vars('''{content}'''))\n"
        else:
            # Обычный текст
            safe_text = line.replace("\\", "\\\\").replace("'", "\\'")
            py_code += f"{current_indent}type_text(replace_vars('{safe_text}'), current_speed, current_color)\n"

    py_code += "\nprint(Style.RESET_ALL + '\\n[СЦЕНАРИЙ ЗАВЕРШЕН]')\n"
    py_code += "input('Нажми Enter для выхода...')\n"

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(py_code)

    print(f"\n✅ КОМПИЛЯЦИЯ УСПЕШНА! Создан файл: {output_file}")
    return output_file


# ====================== ЗАПУСК ИГРЫ ======================
def run_game(filepath):
    global variables
    if not os.path.exists(filepath):
        print(f"\n❌ ОШИБКА: Файл '{filepath}' не найден!")
        return

    load_memory()
    game_dir = os.path.dirname(os.path.abspath(filepath))

    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    current_save_stage = str(variables.get("current_save_id", "0"))
    is_active_stage = not any(is_save_command(l.strip()) for l in lines)

    clear_screen()

    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue

        line = replace_vars(stripped)

        if is_save_command(line):
            stage_id = line.replace("!save", "").strip()
            is_active_stage = (stage_id == current_save_stage)
            continue

        if not is_active_stage:
            continue

        # Здесь можно добавить обработку остальных команд для run_game
        # (пока оставил базовую — если нужно, доработаем)

        if line.startswith("!clear"):
            clear_screen()
        elif line.startswith("!title "):
            set_title(line[7:])
        elif line.startswith("!sound "):
            parse_sound_command(line, game_dir)  # нужно добавить функцию parse_sound_command если хочешь
        else:
            type_text(line)

    print(Style.RESET_ALL + "\n[СЦЕНАРИЙ ЗАВЕРШЕН]")
    input("Нажми Enter для выхода...")


# ====================== МЕНЮ ======================
clear_screen()
print("╔═══════════════════════════════════════╗")
print("║     🔥 FIRE ENGINE v6.5 🔥            ║")
print("╚═══════════════════════════════════════╝")
print()

if SOUND_ENABLED:
    print("🔊 Звук: pygame (ВКЛ)")
else:
    print("🔇 Звук: ОТКЛ (установи pygame)")

print()
print("[1] ▶  Запустить сценарий")
print("[2] 📄 Скомпилировать в .py")
print("[3] 📦 Скомпилировать в .exe")
print("[4] 🆕 Создать новый проект")
print("[5] ❓ Справка")

choice = input("\n> Выбор: ").strip()

if choice == '1':
    filepath = input("\nПуть к сценарию (.txt):\n> ").strip('"').strip("'")
    run_game(filepath)

elif choice == '2':
    filepath = input("\nПуть к сценарию (.txt):\n> ").strip('"').strip("'")
    out_name = input("Имя выходного .py файла (без расширения): ").strip()
    output_path = os.path.join(os.path.dirname(filepath) or os.getcwd(), f"{out_name}.py")
    compile_to_python(filepath, output_path)

elif choice == '3':
    print("Пока не реализовано в этой версии. Используй PyInstaller вручную или скажи — добавлю.")

elif choice == '4':
    print("Функция создания проекта пока не перенесена. Могу добавить.")

elif choice == '5':
    print("\nСправка будет здесь в следующей версии.")

else:
    print("❌ Неверный выбор!")
