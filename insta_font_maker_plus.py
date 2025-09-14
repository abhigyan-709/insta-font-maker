#!/usr/bin/env python3
# insta_font_maker_plus.py
# Interactive Unicode text styler for Instagram (and anywhere you can paste text)
# New: many more styles + decorators/patterns + quick preview loop

import sys, random
from pathlib import Path

# Colors
try:
    from colorama import init as colorama_init, Fore, Style
    colorama_init(autoreset=True)
except Exception:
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


# ----------------- Helpers -----------------

def _map_with_offsets(text, upper_base=None, lower_base=None, digit_base=None):
    out = []
    for ch in text:
        o = ord(ch)
        if 'A' <= ch <= 'Z' and upper_base is not None:
            out.append(chr(upper_base + (o - 65)))
        elif 'a' <= ch <= 'z' and lower_base is not None:
            out.append(chr(lower_base + (o - 97)))
        elif '0' <= ch <= '9' and digit_base is not None:
            out.append(chr(digit_base + (o - 48)))
        else:
            out.append(ch)
    return ''.join(out)

def _combine_each(text, *comb):
    out=[]
    for ch in text:
        if ch.isspace():
            out.append(ch)
        else:
            out.append(ch + ''.join(comb))
    return ''.join(out)

def _space_between(text, spacer=" "):
    return spacer.join(list(text))

def _alt_case(text, start_upper=True):
    res=[]
    up=start_upper
    for c in text:
        if c.isalpha():
            res.append(c.upper() if up else c.lower())
            up = not up
        else:
            res.append(c)
    return ''.join(res)

# Small caps map (best effort)
_SMALL_CAPS = {
    'a':'ᴀ','b':'ʙ','c':'ᴄ','d':'ᴅ','e':'ᴇ','f':'ꜰ','g':'ɢ','h':'ʜ','i':'ɪ','j':'ᴊ',
    'k':'ᴋ','l':'ʟ','m':'ᴍ','n':'ɴ','o':'ᴏ','p':'ᴘ','q':'ǫ','r':'ʀ','s':'s','t':'ᴛ',
    'u':'ᴜ','v':'ᴠ','w':'ᴡ','x':'x','y':'ʏ','z':'ᴢ'
}
def _small_caps(t):
    out=[]
    for ch in t:
        if ch.isalpha():
            out.append(_SMALL_CAPS.get(ch.lower(), ch))
        else:
            out.append(ch)
    return ''.join(out)

# Superscript/subscript limited maps
_SUP = str.maketrans({
    '0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹',
    'a':'ᵃ','b':'ᵇ','c':'ᶜ','d':'ᵈ','e':'ᵉ','f':'ᶠ','g':'ᵍ','h':'ʰ','i':'ⁱ','j':'ʲ',
    'k':'ᵏ','l':'ˡ','m':'ᵐ','n':'ⁿ','o':'ᵒ','p':'ᵖ','q':'ᑫ','r':'ʳ','s':'ˢ','t':'ᵗ',
    'u':'ᵘ','v':'ᵛ','w':'ʷ','x':'ˣ','y':'ʸ','z':'ᶻ',
    'A':'ᴬ','B':'ᴮ','C':'ᶜ','D':'ᴰ','E':'ᴱ','F':'ᶠ','G':'ᴳ','H':'ᴴ','I':'ᴵ','J':'ᴶ',
    'K':'ᴷ','L':'ᴸ','M':'ᴹ','N':'ᴺ','O':'ᴼ','P':'ᴾ','Q':'Q','R':'ᴿ','S':'ˢ','T':'ᵀ',
    'U':'ᵁ','V':'ⱽ','W':'ᵂ','X':'ˣ','Y':'ʸ','Z':'ᶻ','+':'⁺','-':'⁻','=':'⁼','(':'⁽',')':'⁾'
})
_SUB = str.maketrans({
    '0':'₀','1':'₁','2':'₂','3':'₃','4':'₄','5':'₅','6':'₆','7':'₇','8':'₈','9':'₉',
    'a':'ₐ','e':'ₑ','h':'ₕ','i':'ᵢ','j':'ⱼ','k':'ₖ','l':'ₗ','m':'ₘ','n':'ₙ','o':'ₒ',
    'p':'ₚ','r':'ᵣ','s':'ₛ','t':'ₜ','u':'ᵤ','v':'ᵥ','x':'ₓ','+':'₊','-':'₋','=':'₌','(':'₍',')':'₎'
})

# Upside-down / mirrored maps
_UPSIDE_MAP = {
    'a':'ɐ','b':'q','c':'ɔ','d':'p','e':'ǝ','f':'ɟ','g':'ƃ','h':'ɥ','i':'ᴉ','j':'ɾ','k':'ʞ','l':'ʃ','m':'ɯ',
    'n':'u','o':'o','p':'d','q':'b','r':'ɹ','s':'s','t':'ʇ','u':'n','v':'ʌ','w':'ʍ','x':'x','y':'ʎ','z':'z',
    'A':'∀','B':'𐐒','C':'Ɔ','D':'◖','E':'Ǝ','F':'Ⅎ','G':'⅁','H':'H','I':'I','J':'ſ','K':'ʞ','L':'˥','M':'W',
    'N':'N','O':'O','P':'Ԁ','Q':'Ό','R':'ɹ','S':'S','T':'⊥','U':'∩','V':'Λ','W':'M','X':'X','Y':'⅄','Z':'Z',
    '0':'0','1':'Ɩ','2':'ᄅ','3':'Ɛ','4':'ㄣ','5':'ϛ','6':'9','7':'ㄥ','8':'8','9':'6',
    '.':'˙',',':"'",'\'':',','"':',,','`':',',';':'؛','!':'¡','?':'¿','(' :')',')':'(','[':']',']':'[','{':'}','}':'{','<':'>','>':'<','_':'‾'
}
def _upside_down(t):
    return ''.join(_UPSIDE_MAP.get(ch, ch) for ch in t[::-1])

_MIRROR_MAP = {
    'a':'ɒ','b':'d','c':'ɔ','d':'b','e':'ɘ','f':'ɟ','g':'ƃ','h':'ʜ','i':'i','j':'ɿ','k':'ʞ','l':'l','m':'m',
    'n':'ᴎ','o':'o','p':'q','q':'p','r':'ɿ','s':'ƨ','t':'ʇ','u':'u','v':'v','w':'w','x':'x','y':'ʏ','z':'z',
    'A':'A','B':'ᙠ','C':'Ɔ','D':'ᗡ','E':'Ǝ','F':'ᖵ','G':'ꓨ','H':'H','I':'I','J':'Ⴑ','K':'⋊','L':'⅃','M':'M',
    'N':'N','O':'O','P':'ᖈ','Q':'Ọ','R':'Я','S':'Ƨ','T':'T','U':'Ⴎ','V':'Ʌ','W':'MX','X':'X','Y':'ʏ','Z':'Z'
}
def _mirror(t):
    return ''.join(_MIRROR_MAP.get(ch, ch) for ch in t[::-1])

# Zalgo-lite (safe-ish)
ZALGO_UP = [ '\u030d','\u030e','\u0304','\u0305','\u033f','\u0311','\u0306','\u0310','\u0352','\u0357','\u0351','\u0307','\u0308','\u030a','\u0342','\u0343','\u0344','\u034a','\u034b','\u034c','\u0303','\u0302','\u030c','\u0350','\u0300','\u0301','\u030b','\u030f','\u0312','\u0313','\u0314','\u033d','\u0309','\u0363','\u0364','\u0365','\u0366','\u0367','\u0368','\u0369','\u036a','\u036b','\u036c','\u036d','\u036e','\u036f','\u033e','\u035b','\u0346','\u031a' ]
ZALGO_DOWN = [ '\u0316','\u0317','\u0318','\u0319','\u031c','\u031d','\u031e','\u031f','\u0320','\u0324','\u0325','\u0326','\u0329','\u032a','\u032b','\u032c','\u032d','\u032e','\u032f','\u0330','\u0331','\u0332','\u0333','\u0339','\u033a','\u033b','\u033c','\u0345','\u0347','\u0348','\u0349','\u034d','\u034e','\u0353','\u0354','\u0355','\u0356','\u0359','\u035a','\u0323' ]
ZALGO_MID = [ '\u0315','\u031b','\u0340','\u0341','\u0358','\u0321','\u0322','\u0327','\u0328','\u0334','\u0335','\u0336','\u034f','\u035c','\u035d','\u035e','\u035f','\u0360','\u0362','\u0338','\u0337' ]

def zalgo(text, up=2, mid=1, down=2):
    out=[]
    for ch in text:
        if ch.isspace():
            out.append(ch)
            continue
        result = [ch]
        for _ in range(random.randint(0, up)):   result.append(random.choice(ZALGO_UP))
        for _ in range(random.randint(0, mid)):  result.append(random.choice(ZALGO_MID))
        for _ in range(random.randint(0, down)): result.append(random.choice(ZALGO_DOWN))
        out.append(''.join(result))
    return ''.join(out)

# ----------------- Base styles -----------------

def s_bold(t):              return _map_with_offsets(t, 0x1D400, 0x1D41A, 0x1D7CE)
def s_italic(t):            return _map_with_offsets(t, 0x1D434, 0x1D44E, None)
def s_bold_italic(t):       return _map_with_offsets(t, 0x1D468, 0x1D482, None)
def s_sans(t):              return _map_with_offsets(t, 0x1D5A0, 0x1D5BA, 0x1D7E2)     # sans regular
def s_sans_bold(t):         return _map_with_offsets(t, 0x1D5D4, 0x1D5EE, 0x1D7EC)
def s_sans_italic(t):       return _map_with_offsets(t, 0x1D608, 0x1D622, None)        # sans italic
def s_sans_bold_italic(t):  return _map_with_offsets(t, 0x1D63C, 0x1D656, None)
def s_mono(t):              return _map_with_offsets(t, 0x1D670, 0x1D68A, 0x1D7F6)
def s_script_bold(t):       return _map_with_offsets(t, 0x1D4D0, 0x1D4EA, None)
def s_fraktur_bold(t):      return _map_with_offsets(t, 0x1D56C, 0x1D586, None)
def s_double_struck(t):     return _map_with_offsets(t, 0x1D538, 0x1D552, 0x1D7D8)
def s_circled(t):           return _map_with_offsets(t, 0x24B6, 0x24D0, 0x2460)         # 1..10 circled; 0 handled below
def s_circled_neg(t):       return _map_with_offsets(t, 0x1F150, 0x1F170, None)
def s_squared(t):           return _map_with_offsets(t, 0x1F130, 0x1F150, None)
def s_squared_neg(t):       return _map_with_offsets(t, 0x1F170, 0x1F190, None)
def s_fullwidth(t):         # vaporwave
    res=[]
    for ch in t:
        if 33 <= ord(ch) <= 126:
            res.append(chr(ord(ch)+0xFF00-0x20))
        elif ch==' ':
            res.append('　') # fullwidth space
        else:
            res.append(ch)
    return ''.join(res)
def s_small_caps(t):        return _small_caps(t)
def s_superscript(t):       return t.translate(_SUP)
def s_subscript(t):         return t.translate(_SUB)
def s_upside_down(t):       return _upside_down(t)
def s_mirror(t):            return _mirror(t)
def s_underline(t):         return _combine_each(t, '\u0332')
def s_double_underline(t):  return _combine_each(t, '\u0333')
def s_wave_underline(t):    return _combine_each(t, '\u0347')  # dotted below + ripple-like
def s_dotted_underline(t):  return _combine_each(t, '\u0324')  # diaeresis below

STYLES = [
    ("Bold", s_bold, "Thick serif math bold"),
    ("Italic", s_italic, "Serif italic"),
    ("Bold Italic", s_bold_italic, "Serif bold italic"),
    ("Sans", s_sans, "Clean sans"),
    ("Sans Bold", s_sans_bold, "Clean sans bold"),
    ("Sans Italic", s_sans_italic, "Clean sans italic"),
    ("Sans Bold Italic", s_sans_bold_italic, "Clean sans bold italic"),
    ("Monospace", s_mono, "Typewriter"),
    ("Script (Bold)", s_script_bold, "Fancy cursive"),
    ("Fraktur (Bold)", s_fraktur_bold, "Gothic"),
    ("Double-Struck", s_double_struck, "Blackboard bold"),
    ("Circled", s_circled, "ⒶⒷⒸ"),
    ("Circled (Inverse)", s_circled_neg, "🄰🄱🄲"),
    ("Squared", s_squared, "🄰 style"),
    ("Squared (Inverse)", s_squared_neg, "🅰 style"),
    ("Fullwidth (Vaporwave)", s_fullwidth, "Ｆｕｌｌｗｉｄｔｈ"),
    ("Small Caps", s_small_caps, "ᴄᴏᴍᴘᴀᴄᴛ ᴄᴀᴘs"),
    ("Superscript Tiny", s_superscript, "¹²³ ᵗᶦⁿʸ"),
    ("Subscript Tiny", s_subscript, "₁₂₃ ₜᵢₙᵧ"),
    ("Upside-Down", s_upside_down, "flip + reverse"),
    ("Mirror", s_mirror, "mirror reverse"),
    ("Underline", s_underline, "combining underline"),
    ("Double Underline", s_double_underline, "combining double underline"),
    ("Wave Underline", s_wave_underline, "dotted/wave below"),
    ("Dotted Underline", s_dotted_underline, "dots below"),
]

# Fix for circled zero
def _fix_digits(style_func):
    def wrapper(t):
        s = style_func(t)
        s = s.replace('0', '⓪') if style_func in (s_circled,) else s
        return s
    return wrapper
STYLES[11] = (STYLES[11][0], _fix_digits(s_circled), STYLES[11][2])

# ----------------- Decorators / Patterns -----------------

def d_none(t): return t
def d_sparkles(t): return f"✨ {t} ✨"
def d_fire(t): return f"🔥 {t} 🔥"
def d_stars(t): return f"★彡 {t} 彡★"
def d_arrows(t): return f"➤ {t} ◀"
def d_hearts(t): return f"♥ {t} ♥"
def d_brackets(t): return f"『 {t} 』"
def d_curly(t): return f"⟬ {t} ⟭"
def d_box_light(t):
    lines = t.splitlines() or [t]
    w = max(len(line) for line in lines)
    top = "┌" + "─"*w + "┐"
    bot = "└" + "─"*w + "┘"
    mid = [ "│" + line.ljust(w) + "│" for line in lines ]
    return '\n'.join([top, *mid, bot])
def d_box_heavy(t):
    lines = t.splitlines() or [t]
    w = max(len(line) for line in lines)
    top = "┏" + "━"*w + "┓"
    bot = "┗" + "━"*w + "┛"
    mid = [ "┃" + line.ljust(w) + "┃" for line in lines ]
    return '\n'.join([top, *mid, bot])
def d_wave_space(t): return _space_between(t, " ~ ")
def d_aesthetic_space(t): return _space_between(t, " ")
def d_dot_space(t): return _space_between(t, "·")
def d_alt_case(t): return _alt_case(t, True)
def d_alt_case_lower(t): return _alt_case(t, False)
def d_zalgo_soft(t): return zalgo(t, up=1, mid=0, down=1)
def d_zalgo_med(t): return zalgo(t, up=2, mid=1, down=2)

DECORATORS = [
    ("None", d_none, "no decoration"),
    ("Sparkles", d_sparkles, "✨ wrap"),
    ("Fire", d_fire, "🔥 wrap"),
    ("Stars", d_stars, "fancy star wrap"),
    ("Arrows", d_arrows, "arrow heads"),
    ("Hearts", d_hearts, "♥ wrap"),
    ("Brackets", d_brackets, "『 』frame"),
    ("Curly Frame", d_curly, "⟬ ⟭ frame"),
    ("Light Box", d_box_light, "box-drawing"),
    ("Heavy Box", d_box_heavy, "box-drawing bold"),
    ("Wave Spaced", d_wave_space, "a ~ e ~ s ~ t"),
    ("Aesthetic Spaced", d_aesthetic_space, "a e s t h e t i c"),
    ("Dot Spaced", d_dot_space, "d·o·t·s"),
    ("Alt Case (Start Upper)", d_alt_case, "AlTeRnAtInG"),
    ("Alt Case (Start Lower)", d_alt_case_lower, "aLtErNaTiNg"),
    ("Zalgo Soft", d_zalgo_soft, "light glitch"),
    ("Zalgo Medium", d_zalgo_med, "glitchier"),
]

BANNER = f"""{Fore.CYAN}{Style.BRIGHT}
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃          Instagram Text Styler (Unicode CLI)        ┃
┃         — more fonts, patterns & frames —           ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛{Style.RESET_ALL}
"""

def prompt_text():
    print(f"{Fore.YELLOW}Enter your text to style (or empty to exit):{Fore.RESET}")
    txt = input("> ").rstrip("\n")
    if not txt:
        print(Fore.RED + "Cancelled.")
        sys.exit(0)
    return txt

def print_menu():
    print(f"\n{Fore.CYAN}{Style.BRIGHT}Choose a base style:{Style.RESET_ALL}")
    for i,(name,_,desc) in enumerate(STYLES, start=1):
        print(f"  {Fore.GREEN}{i:2d}{Fore.RESET}. {name} {Fore.BLUE}- {desc}{Fore.RESET}")
    print(f"  {Fore.GREEN} 0{Fore.RESET}. Exit")

def print_decor_menu():
    print(f"\n{Fore.MAGENTA}{Style.BRIGHT}Choose a decorator / pattern:{Style.RESET_ALL}")
    for i,(name,_,desc) in enumerate(DECORATORS, start=1):
        print(f"  {Fore.GREEN}{i:2d}{Fore.RESET}. {name} {Fore.BLUE}- {desc}{Fore.RESET}")
    print(f"  {Fore.GREEN} 0{Fore.RESET}. No decorator")

def choose(max_n, can_zero=True):
    while True:
        raw = input(f"{Fore.YELLOW}Enter option number:{Fore.RESET} ").strip()
        if not raw.isdigit():
            print(Fore.RED + "Invalid. Enter a number.")
            continue
        val = int(raw)
        if (can_zero and val==0) or (1 <= val <= max_n):
            return val
        print(Fore.RED + "Out of range. Try again.")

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
        # 1) choose base style
        print_menu()
        s_idx = choose(len(STYLES), can_zero=True)
        if s_idx == 0:
            print(Fore.GREEN + "Bye!"); return
        style_name, style_fn, _ = STYLES[s_idx-1]
        styled = style_fn(txt)

        # 2) choose decorator
        print_decor_menu()
        d_idx = choose(len(DECORATORS), can_zero=True)
        if d_idx != 0:
            deco_name, deco_fn, _ = DECORATORS[d_idx-1]
            styled = deco_fn(styled)
            deco_label = f" + {deco_name}"
        else:
            deco_label = ""

        print(f"\n{Fore.MAGENTA}{Style.BRIGHT}Preview — {style_name}{deco_label}:{Style.RESET_ALL}")
        print(styled)
        print()

        print(f"{Fore.CYAN}Actions:{Fore.RESET} [C]opy, [S]ave, [A]gain (same text), [N]ew text, [Q]uit")
        action = input("> ").strip().lower()

        if action == 'c':
            maybe_copy_clipboard(styled)
        elif action == 's':
            maybe_write_file(styled)
        elif action == 'a':
            continue
        elif action == 'n':
            txt = prompt_text()
        elif action == 'q':
            print(Fore.GREEN + "Done. Goodbye!")
            break
        else:
            print(Fore.YELLOW + "Back to menu…")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n" + Fore.RED + "Interrupted. Bye!")

