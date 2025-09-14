#!/usr/bin/env python3
# insta_font_maker.py
# Interactive CLI: pick a style -> get Unicode-styled text for Instagram (DM/bio/caption)

import sys
from pathlib import Path

# Colors
try:
    from colorama import init as colorama_init, Fore, Style
    colorama_init(autoreset=True)
except Exception:
    # safe fallbacks if colorama isn't installed
    class _F: RESET=""; RED=""; GREEN=""; CYAN=""; YELLOW=""; MAGENTA=""; BLUE="";
    Fore = _F()
    class _S: RESET_ALL=""; BRIGHT="";
    Style = _S()

# Optional clipboard support
try:
    import pyperclip
    HAS_CLIP = True
except Exception:
    HAS_CLIP = False

# ---------- Core helpers ----------

def _map_with_offsets(text, upper_base=None, lower_base=None, digit_base=None):
    """
    Map ASCII A-Z, a-z, 0-9 to mathematical alphabets by offset bases.
    If a base is None, keep characters as-is.
    """
    out = []
    for ch in text:
        o = ord(ch)
        if 'A' <= ch <= 'Z' and upper_base is not None:
            out.append(chr(upper_base + (o - ord('A'))))
        elif 'a' <= ch <= 'z' and lower_base is not None:
            out.append(chr(lower_base + (o - ord('a'))))
        elif '0' <= ch <= '9' and digit_base is not None:
            out.append(chr(digit_base + (o - ord('0'))))
        else:
            out.append(ch)
    return ''.join(out)

def _combine_each(text, comb_char):
    # combine mark after each visible char (skip spaces)
    out = []
    for ch in text:
        if ch.isspace():
            out.append(ch)
        else:
            out.append(ch + comb_char)
    return ''.join(out)

# Small-caps mapping (best-effort coverage)
_SMALL_CAPS = {
    'a':'ᴀ','b':'ʙ','c':'ᴄ','d':'ᴅ','e':'ᴇ','f':'ꜰ','g':'ɢ','h':'ʜ','i':'ɪ','j':'ᴊ',
    'k':'ᴋ','l':'ʟ','m':'ᴍ','n':'ɴ','o':'ᴏ','p':'ᴘ','q':'ǫ','r':'ʀ','s':'s','t':'ᴛ',
    'u':'ᴜ','v':'ᴠ','w':'ᴡ','x':'x','y':'ʏ','z':'ᴢ'
}
def _to_small_caps(text):
    out=[]
    for ch in text:
        if 'a' <= ch <= 'z':
            out.append(_SMALL_CAPS.get(ch, ch))
        elif 'A' <= ch <= 'Z':
            out.append(_SMALL_CAPS.get(ch.lower(), ch))
        else:
            out.append(ch)
    return ''.join(out)

# ---------- Styles (Unicode mathematical alphabets) ----------
# References: https://unicode.org/charts/ (Mathematical Alphanumeric Symbols)

def style_bold(t):
    # Bold A-Z: 1D400, a-z: 1D41A, digits: 1D7CE
    return _map_with_offsets(t, 0x1D400, 0x1D41A, 0x1D7CE)

def style_italic(t):
    # Italic A-Z: 1D434, a-z: 1D44E (digits not supported -> keep)
    return _map_with_offsets(t, 0x1D434, 0x1D44E, None)

def style_bold_italic(t):
    # Bold Italic A-Z: 1D468, a-z: 1D482
    return _map_with_offsets(t, 0x1D468, 0x1D482, None)

def style_sans_bold(t):
    # Sans-serif Bold A-Z: 1D5D4, a-z: 1D5EE, digits: 1D7EC
    return _map_with_offsets(t, 0x1D5D4, 0x1D5EE, 0x1D7EC)

def style_mono(t):
    # Monospace A-Z: 1D670, a-z: 1D68A, digits: 1D7F6
    return _map_with_offsets(t, 0x1D670, 0x1D68A, 0x1D7F6)

def style_script(t):
    # Use Bold Script (complete set): A-Z: 1D4D0, a-z: 1D4EA
    return _map_with_offsets(t, 0x1D4D0, 0x1D4EA, None)

def style_fraktur(t):
    # Bold Fraktur (complete set): A-Z: 1D56C, a-z: 1D586
    return _map_with_offsets(t, 0x1D56C, 0x1D586, None)

def style_underline(t):
    return _combine_each(t, '\u0332')  # combining low line

def style_double_underline(t):
    return _combine_each(t, '\u0333')  # combining double low line

def style_small_caps(t):
    return _to_small_caps(t)

STYLES = [
    ("Bold", style_bold, "Thick, attention-grabbing"),
    ("Italic", style_italic, "Slanted look"),
    ("Bold Italic", style_bold_italic, "Bold + slanted"),
    ("Sans-Serif Bold", style_sans_bold, "Clean bold sans"),
    ("Monospace", style_mono, "Typewriter vibe"),
    ("Script / Cursive (Bold)", style_script, "Fancy handwriting"),
    ("Fraktur (Bold)", style_fraktur, "Gothic/blackletter look"),
    ("Underline", style_underline, "Combining underline"),
    ("Double Underline", style_double_underline, "Combining double underline"),
    ("Small Caps", style_small_caps, "Compact caps style"),
]

BANNER = f"""{Fore.CYAN}{Style.BRIGHT}
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃      Instagram Text Styler (Unicode CLI)    ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛{Style.RESET_ALL}
"""

def prompt_text():
    print(f"{Fore.YELLOW}Enter your text to style (or leave empty to cancel):{Fore.RESET}")
    txt = input("> ").rstrip("\n")
    if not txt:
        print(Fore.RED + "Cancelled.")
        sys.exit(0)
    return txt

def print_menu():
    print(f"\n{Fore.CYAN}{Style.BRIGHT}Choose a style:{Style.RESET_ALL}")
    for i, (name, _, desc) in enumerate(STYLES, start=1):
        print(f"  {Fore.GREEN}{i:2d}{Fore.RESET}. {name} {Fore.BLUE}- {desc}{Fore.RESET}")
    print(f"  {Fore.GREEN} 0{Fore.RESET}. Exit")

def choose_style():
    while True:
        try:
            choice = int(input(f"{Fore.YELLOW}Enter option number:{Fore.RESET} ").strip())
            if choice == 0:
                print(Fore.RED + "Bye!"); sys.exit(0)
            if 1 <= choice <= len(STYLES):
                return choice - 1
        except ValueError:
            pass
        print(Fore.RED + "Invalid choice. Try again.")

def maybe_copy_clipboard(txt):
    if not HAS_CLIP:
        print(f"{Fore.YELLOW}Clipboard not available (install pyperclip).{Fore.RESET}")
        return
    try:
        pyperclip.copy(txt)
        print(Fore.GREEN + "✔ Copied to clipboard.")
    except Exception as e:
        print(Fore.RED + f"Clipboard copy failed: {e}")

def maybe_write_file(txt):
    print(f"{Fore.CYAN}Save to a .txt file? {Fore.RESET}[y/N]: ", end="")
    ans = input("").strip().lower()
    if ans != 'y':
        return
    out_dir = Path("styled_outputs")
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"{Fore.YELLOW}File name (without extension):{Fore.RESET} ", end="")
    name = input("").strip() or "styled_text"
    p = out_dir / f"{name}.txt"
    try:
        p.write_text(txt, encoding="utf-8")
        print(Fore.GREEN + f"✔ Saved: {p.resolve()}")
    except Exception as e:
        print(Fore.RED + f"Failed to write file: {e}")

def main():
    print(BANNER)
    txt = prompt_text()

    while True:
        print_menu()
        idx = choose_style()
        style_name, fn, _ = STYLES[idx]
        styled = fn(txt)

        print(f"\n{Fore.MAGENTA}{Style.BRIGHT}Preview — {style_name}:{Style.RESET_ALL}")
        print(styled)
        print()

        # Quick actions
        print(f"{Fore.CYAN}Actions:{Fore.RESET} [C]opy to clipboard, [S]ave to file, [A]gain with same text, [N]ew text, [Q]uit")
        action = input("> ").strip().lower()

        if action == 'c':
            maybe_copy_clipboard(styled)
        elif action == 's':
            maybe_write_file(styled)
        elif action == 'a':
            # continue with same text, open menu again
            continue
        elif action == 'n':
            txt = prompt_text()
        elif action == 'q':
            print(Fore.GREEN + "Done. Goodbye!")
            break
        else:
            print(Fore.YELLOW + "Okay, taking you back to the menu…")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n" + Fore.RED + "Interrupted. Bye!")

