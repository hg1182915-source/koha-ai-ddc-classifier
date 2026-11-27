"""
C.A. Cutter / Cutter-Sanborn Author Mark Generator
Supports:
1. Two-Figure and Three-Figure algorithmic Cutter calculation (e.g., P56m, P56)
2. 3-Letter author designation (e.g., 'PIN' or 'PINm')
3. 4-Letter author designation (e.g., 'PINT')
4. 1-Letter author initial (e.g., 'P')
5. Custom call number prefix and publication year formatting
"""
import re
from typing import Optional

# Stop words / Initial articles to ignore when creating the work mark
INITIAL_ARTICLES = {"a", "an", "the", "le", "la", "les", "der", "die", "das", "un", "une", "el", "los", "las"}

def clean_author_surname(author: str) -> str:
    """Extracts the primary surname or main entry name."""
    if not author or not author.strip():
        return ""
    
    clean = author.strip()
    if "," in clean:
        surname = clean.split(",")[0].strip()
    else:
        parts = clean.split()
        surname = parts[-1] if parts else ""
        
    # Remove dates, brackets, punctuation (e.g. "Pratt, Philip J., 1945-")
    surname = re.sub(r'[^a-zA-Z]', '', surname)
    return surname.capitalize()

def get_work_mark(title: str) -> str:
    """Gets the lowercase initial letter of title, ignoring leading articles."""
    if not title:
        return ""
    words = re.findall(r'[a-zA-Z0-9]+', title.lower())
    if not words:
        return ""
    if words[0] in INITIAL_ARTICLES and len(words) > 1:
        return words[1][0].lower()
    return words[0][0].lower()

def generate_cutter_sanborn(author: str, title: str = "", style: str = "cutter") -> str:
    """
    Generates an author call number mark.
    style options:
      - 'cutter': C.A. Cutter with title work mark (e.g. P56m)
      - 'cutter_simple': C.A. Cutter numbers only (e.g. P56)
      - 'three_letter': 3 letters uppercase (e.g. PIN)
      - 'three_letter_work': 3 letters + work mark (e.g. PINm)
      - 'four_letter': 4 letters uppercase (e.g. PINT)
      - 'first_letter': 1 letter uppercase (e.g. P)
    """
    surname = clean_author_surname(author)
    work_mark = get_work_mark(title)
    
    if not surname:
        # If no author, base on title
        title_word = ""
        words = re.findall(r'[a-zA-Z]+', title)
        for w in words:
            if w.lower() not in INITIAL_ARTICLES:
                title_word = w.capitalize()
                break
        surname = title_word if title_word else "Gen"

    first_char = surname[0].upper()
    rest = surname[1:].lower() if len(surname) > 1 else ""

    # Style: First Letter Only
    if style == "first_letter":
        return first_char

    # Style: 3 Letters
    if style == "three_letter":
        code = surname[:3].upper()
        return code.ljust(3, 'X') if len(code) < 3 else code

    # Style: 3 Letters + work mark
    if style == "three_letter_work":
        code = surname[:3].upper()
        if len(code) < 3:
            code = code.ljust(3, 'X')
        return f"{code}{work_mark}" if work_mark else code

    # Style: 4 Letters
    if style == "four_letter":
        code = surname[:4].upper()
        return code.ljust(4, 'X') if len(code) < 4 else code

    # Algorithmic Cutter-Sanborn Table approximation
    digits = []
    char_map = {
        'a': '2', 'b': '2', 'c': '3', 'd': '3', 'e': '4', 'f': '4', 'g': '4', 'h': '4',
        'i': '5', 'j': '5', 'k': '5', 'l': '5', 'm': '6', 'n': '6', 'o': '6', 'p': '7',
        'q': '7', 'r': '7', 's': '8', 't': '8', 'u': '9', 'v': '9', 'w': '9', 'x': '9',
        'y': '9', 'z': '9'
    }

    if first_char in "AEIOU":
        vowel_map = {
            'b': '2', 'c': '2', 'd': '3', 'f': '3', 'g': '3', 'h': '3',
            'l': '4', 'm': '4', 'n': '5', 'p': '6', 'q': '6', 'r': '7',
            's': '8', 't': '8', 'u': '9', 'v': '9', 'w': '9', 'x': '9', 'y': '9', 'z': '9'
        }
        for ch in rest[:2]:
            digits.append(vowel_map.get(ch, char_map.get(ch, '5')))
    elif first_char == "S":
        s_map = {
            'a': '2', 'b': '2', 'c': '3', 'd': '3', 'e': '4', 'f': '4', 'g': '4',
            'h': '5', 'i': '6', 'j': '6', 'k': '6', 'l': '6', 'm': '7', 'n': '7',
            'o': '7', 'p': '7', 'q': '7', 'r': '7', 't': '8', 'u': '9', 'v': '9',
            'w': '9', 'x': '9', 'y': '9', 'z': '9'
        }
        for ch in rest[:2]:
            digits.append(s_map.get(ch, char_map.get(ch, '5')))
    else:
        for ch in rest[:2]:
            digits.append(char_map.get(ch, '5'))

    while len(digits) < 2:
        digits.append('1')
        
    num_str = "".join(digits[:2])
    cutter = f"{first_char}{num_str}"

    if style == "cutter" and work_mark:
        cutter += work_mark
        
    return cutter

def make_call_number(
    ddc: str,
    author: str,
    title: str = "",
    style: str = "cutter",
    prefix: str = "",
    pub_year: str = ""
) -> str:
    """
    Produces the full shelf call number:
    e.g. 'R 610.73 PIN 2021' or '610.73 P56m'
    """
    ddc_str = ddc.strip() if ddc else "000"
    cutter_mark = generate_cutter_sanborn(author, title, style=style)
    
    parts = []
    if prefix and prefix.strip():
        parts.append(prefix.strip())
    parts.append(ddc_str)
    if cutter_mark:
        parts.append(cutter_mark)
    if pub_year and pub_year.strip():
        parts.append(pub_year.strip())
        
    return " ".join(parts).strip()
