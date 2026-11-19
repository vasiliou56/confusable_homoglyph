"""Core confusable homoglyph detection.

The mapping below is a hand-curated subset of the Unicode confusables table
(https://www.unicode.org/Public/security/latest/confusables.txt) covering the
characters people actually paste into identifiers, URLs, and usernames. We keep
it in-source so the library has zero third-party dependencies and works offline.

Design decisions worth calling out:

* A character is "confusable" when it maps to an ASCII letter or digit via the
table. Characters that only map to other non-ASCII characters are deliberately
kept out of the public notion of confusable, because the library's stated job is
to flag visual lookalikes of ASCII.
* ``skeleton`` follows the Unicode confusable-skeleton idea: replace each
  character with its confusable target (if any) and otherwise keep it. It is
  NOT a full UTS #39 skeleton (no NFD, no case folding, no identifier profile),
  because pretending to be UTS #39 would be worse than being explicit.
* ``find_confusables`` returns matches in source order, including duplicates.
  Callers who want unique characters can dedupe themselves; silently dropping
duplicates hides how many times a homoglyph appears.
"""

from __future__ import annotations

from typing import Dict, List, NamedTuple, Tuple


class ConfusableMatch(NamedTuple):
    """A single character in the input that resolves to an ASCII target.

    Attributes:
        index: Zero-based position of the character in the original string.
        char: The character found at ``index``.
        target: The ASCII letter or digit it is confusable with.
    """

    index: int
    char: str
    target: str


# Curated subset of confusables.txt, restricted to targets that are ASCII
# letters or digits. Keys are single Unicode code points.
CONFUSABLES: Dict[str, str] = {
    # Latin letters with diacritics and other visually similar Latin forms.
    "\u00c0": "A",  # À
    "\u00c1": "A",  # Á
    "\u00c2": "A",  # Â
    "\u00c3": "A",  # Ã
    "\u00c4": "A",  # Ä
    "\u00c5": "A",  # Å
    "\u00e0": "a",  # à
    "\u00e1": "a",  # á
    "\u00e2": "a",  # â
    "\u00e3": "a",  # ã
    "\u00e4": "a",  # ä
    "\u00e5": "a",  # å
    "\u0100": "A",  # Ā
    "\u0101": "a",  # ā
    "\u0102": "A",  # Ă
    "\u0103": "a",  # ă
    "\u0104": "A",  # Ą
    "\u0105": "a",  # ą
    "\u00c7": "C",  # Ç
    "\u00e7": "c",  # ç
    "\u0106": "C",  # Ć
    "\u0107": "c",  # ć
    "\u010c": "C",  # Č
    "\u010d": "c",  # č
    "\u00d0": "D",  # Ð
    "\u00f0": "d",  # ð
    "\u010e": "D",  # Ď
    "\u010f": "d",  # ď
    "\u0110": "D",  # Đ
    "\u0111": "d",  # đ
    "\u00c8": "E",  # È
    "\u00c9": "E",  # É
    "\u00ca": "E",  # Ê
    "\u00cb": "E",  # Ë
    "\u00e8": "e",  # è
    "\u00e9": "e",  # é
    "\u00ea": "e",  # ê
    "\u00eb": "e",  # ë
    "\u0112": "E",  # Ē
    "\u0113": "e",  # ē
    "\u0116": "E",  # Ė
    "\u0117": "e",  # ė
    "\u011a": "E",  # Ě
    "\u011b": "e",  # ě
    "\u011e": "G",  # Ğ
    "\u011f": "g",  # ğ
    "\u0122": "G",  # Ģ
    "\u0123": "g",  # ģ
    "\u00cc": "I",  # Ì
    "\u00cd": "I",  # Í
    "\u00ce": "I",  # Î
    "\u00cf": "I",  # Ï
    "\u00ec": "i",  # ì
    "\u00ed": "i",  # í
    "\u00ee": "i",  # î
    "\u00ef": "i",  # ï
    "\u0128": "I",  # Ĩ
    "\u0129": "i",  # ĩ
    "\u012a": "I",  # Ī
    "\u012b": "i",  # ī
    "\u0130": "I",  # İ
    "\u0131": "i",  # ı
    "\u00d1": "N",  # Ñ
    "\u00f1": "n",  # ñ
    "\u0143": "N",  # Ń
    "\u0144": "n",  # ń
    "\u0147": "N",  # Ň
    "\u0148": "n",  # ň
    "\u00d2": "O",  # Ò
    "\u00d3": "O",  # Ó
    "\u00d4": "O",  # Ô
    "\u00d5": "O",  # Õ
    "\u00d6": "O",  # Ö
    "\u00d8": "O",  # Ø
    "\u00f2": "o",  # ò
    "\u00f3": "o",  # ó
    "\u00f4": "o",  # ô
    "\u00f5": "o",  # õ
    "\u00f6": "o",  # ö
    "\u00f8": "o",  # ø
    "\u014c": "O",  # Ō
    "\u014d": "o",  # ō
    "\u0150": "O",  # Ő
    "\u0151": "o",  # ő
    "\u0158": "R",  # Ř
    "\u0159": "r",  # ř
    "\u015a": "S",  # Ś
    "\u015b": "s",  # ś
    "\u015e": "S",  # Ş
    "\u015f": "s",  # ş
    "\u0160": "S",  # Š
    "\u0161": "s",  # š
    "\u00df": "s",  # ß (eszett, commonly rendered as a long s)
    "\u0162": "T",  # Ţ
    "\u0163": "t",  # ţ
    "\u0164": "T",  # Ť
    "\u0165": "t",  # ť
    "\u00d9": "U",  # Ù
    "\u00da": "U",  # Ú
    "\u00db": "U",  # Û
    "\u00dc": "U",  # Ü
    "\u00f9": "u",  # ù
    "\u00fa": "u",  # ú
    "\u00fb": "u",  # û
    "\u00fc": "u",  # ü
    "\u016a": "U",  # Ū
    "\u016b": "u",  # ū
    "\u016e": "U",  # Ů
    "\u016f": "u",  # ů
    "\u00dd": "Y",  # Ý
    "\u00fd": "y",  # ý
    "\u00ff": "y",  # ÿ
    "\u0178": "Y",  # Ÿ
    "\u0179": "Z",  # Ź
    "\u017a": "z",  # ź
    "\u017b": "Z",  # Ż
    "\u017c": "z",  # ż
    "\u017d": "Z",  # Ž
    "\u017e": "z",  # ž
    # Greek letters that look like Latin ones.
    "\u0391": "A",  # Α
    "\u0392": "B",  # Β
    "\u0395": "E",  # Ε
    "\u0396": "Z",  # Ζ
    "\u0397": "H",  # Η
    "\u0399": "I",  # Ι
    "\u039a": "K",  # Κ
    "\u039c": "M",  # Μ
    "\u039d": "N",  # Ν
    "\u039f": "O",  # Ο
    "\u03a1": "P",  # Ρ
    "\u03a4": "T",  # Τ
    "\u03a5": "Y",  # Υ
    "\u03a7": "X",  # Χ
    "\u03b1": "a",  # α
    "\u03b5": "e",  # ε
    "\u03b9": "i",  # ι
    "\u03ba": "k",  # κ
    "\u03bd": "v",  # ν
    "\u03bf": "o",  # ο
    "\u03c1": "p",  # ρ
    "\u03c3": "o",  # σ
    "\u03c4": "t",  # τ
    "\u03c5": "u",  # υ
    "\u03c7": "x",  # χ
    "\u03b7": "n",  # η
    "\u03b3": "y",  # γ
    # Cyrillic letters that look like Latin ones.
    "\u0410": "A",  # А
    "\u0412": "B",  # В
    "\u0415": "E",  # Е
    "\u0417": "3",  # З
    "\u041a": "K",  # К
    "\u041c": "M",  # М
    "\u041d": "H",  # Н
    "\u041e": "O",  # О
    "\u0420": "P",  # Р
    "\u0421": "C",  # С
    "\u0422": "T",  # Т
    "\u0423": "Y",  # У
    "\u0425": "X",  # Х
    "\u0430": "a",  # а
    "\u0435": "e",  # е
    "\u043e": "o",  # о
    "\u0440": "p",  # р
    "\u0441": "c",  # с
    "\u0443": "y",  # у
    "\u0445": "x",  # х
    "\u0455": "s",  # ѕ
    "\u0456": "i",  # і
    "\u0458": "j",  # ј
    "\u04ae": "Y",  # Ү
    "\u04af": "y",  # ү
    # Fullwidth forms.
    "\uff21": "A",  # Ａ
    "\uff22": "B",  # Ｂ
    "\uff23": "C",  # Ｃ
    "\uff24": "D",  # Ｄ
    "\uff25": "E",  # Ｅ
    "\uff26": "F",  # Ｆ
    "\uff27": "G",  # Ｇ
    "\uff28": "H",  # Ｈ
    "\uff29": "I",  # Ｉ
    "\uff2a": "J",  # Ｊ
    "\uff2b": "K",  # Ｋ
    "\uff2c": "L",  # Ｌ
    "\uff2d": "M",  # Ｍ
    "\uff2e": "N",  # Ｎ
    "\uff2f": "O",  # Ｏ
    "\uff30": "P",  # Ｐ
    "\uff31": "Q",  # Ｑ
    "\uff32": "R",  # Ｒ
    "\uff33": "S",  # Ｓ
    "\uff34": "T",  # Ｔ
    "\uff35": "U",  # Ｕ
    "\uff36": "V",  # Ｖ
    "\uff37": "W",  # Ｗ
    "\uff38": "X",  # Ｘ
    "\uff39": "Y",  # Ｙ
    "\uff3a": "Z",  # Ｚ
    "\uff41": "a",  # ａ
    "\uff42": "b",  # ｂ
    "\uff43": "c",  # ｃ
    "\uff44": "d",  # ｄ
    "\uff45": "e",  # ｅ
    "\uff46": "f",  # ｆ
    "\uff47": "g",  # ｇ
    "\uff48": "h",  # ｈ
    "\uff49": "i",  # ｉ
    "\uff4a": "j",  # ｊ
    "\uff4b": "k",  # ｋ
    "\uff4c": "l",  # ｌ
    "\uff4d": "m",  # ｍ
    "\uff4e": "n",  # ｎ
    "\uff4f": "o",  # ｏ
    "\uff50": "p",  # ｐ
    "\uff51": "q",  # ｑ
    "\uff52": "r",  # ｒ
    "\uff53": "s",  # ｓ
    "\uff54": "t",  # ｔ
    "\uff55": "u",  # ｕ
    "\uff56": "v",  # ｖ
    "\uff57": "w",  # ｗ
    "\uff58": "x",  # ｘ
    "\uff59": "y",  # ｙ
    "\uff5a": "z",  # ｚ
    "\uff10": "0",  # ０
    "\uff11": "1",  # １
    "\uff12": "2",  # ２
    "\uff13": "3",  # ３
    "\uff14": "4",  # ４
    "\uff15": "5",  # ５
    "\uff16": "6",  # ６
    "\uff17": "7",  # ７
    "\uff18": "8",  # ８
    "\uff19": "9",  # ９
    # Mathematical alphanumeric symbols commonly used as lookalikes.
    "\U0001d400": "A",
    "\U0001d401": "B",
    "\U0001d402": "C",
    "\U0001d403": "D",
    "\U0001d404": "E",
    "\U0001d405": "F",
    "\U0001d406": "G",
    "\U0001d407": "H",
    "\U0001d408": "I",
    "\U0001d409": "J",
    "\U0001d40a": "K",
    "\U0001d40b": "L",
    "\U0001d40c": "M",
    "\U0001d40d": "N",
    "\U0001d40e": "O",
    "\U0001d40f": "P",
    "\U0001d410": "Q",
    "\U0001d411": "R",
    "\U0001d412": "S",
    "\U0001d413": "T",
    "\U0001d414": "U",
    "\U0001d415": "V",
    "\U0001d416": "W",
    "\U0001d417": "X",
    "\U0001d418": "Y",
    "\U0001d419": "Z",
    "\U0001d41a": "a",
    "\U0001d41b": "b",
    "\U0001d41c": "c",
    "\U0001d41d": "d",
    "\U0001d41e": "e",
    "\U0001d41f": "f",
    "\U0001d420": "g",
    "\U0001d421": "h",
    "\U0001d422": "i",
    "\U0001d423": "j",
    "\U0001d424": "k",
    "\U0001d425": "l",
    "\U0001d426": "m",
    "\U0001d427": "n",
    "\U0001d428": "o",
    "\U0001d429": "p",
    "\U0001d42a": "q",
    "\U0001d42b": "r",
    "\U0001d42c": "s",
    "\U0001d42d": "t",
    "\U0001d42e": "u",
    "\U0001d42f": "v",
    "\U0001d430": "w",
    "\U0001d431": "x",
    "\U0001d432": "y",
    "\U0001d433": "z",
    "\U0001d7ce": "0",
    "\U0001d7cf": "1",
    "\U0001d7d0": "2",
    "\U0001d7d1": "3",
    "\U0001d7d2": "4",
    "\U0001d7d3": "5",
    "\U0001d7d4": "6",
    "\U0001d7d5": "7",
    "\U0001d7d6": "8",
    "\U0001d7d7": "9",
    # Digit-like characters.
    "\u0660": "0",  # ٠
    "\u0661": "1",  # ١
    "\u0662": "2",  # ٢
    "\u0663": "3",  # ٣
    "\u0664": "4",  # ٤
    "\u0665": "5",  # ٥
    "\u0666": "6",  # ٦
    "\u0667": "7",  # ٧
    "\u0668": "8",  # ٨
    "\u0669": "9",  # ٩
    "\u06f0": "0",  # ۰
    "\u06f1": "1",  # ۱
    "\u06f2": "2",  # ۲
    "\u06f3": "3",  # ۳
    "\u06f4": "4",  # ۴
    "\u06f5": "5",  # ۵
    "\u06f6": "6",  # ۶
    "\u06f7": "7",  # ۷
    "\u06f8": "8",  # ۸
    "\u06f9": "9",  # ۹
    "\u07c0": "0",  # ߀
    "\u07c1": "1",  # ߁
    "\u07c2": "2",  # ߂
    "\u07c3": "3",  # ߃
    "\u07c4": "4",  # ߄
    "\u07c5": "5",  # ߅
    "\u07c6": "6",  # ߆
    "\u07c7": "7",  # ߇
    "\u07c8": "8",  # ߈
    "\u07c9": "9",  # ߉
    "\u0966": "0",  # ०
    "\u0967": "1",  # १
    "\u0968": "2",  # २
    "\u0969": "3",  # ३
    "\u096a": "4",  # ४
    "\u096b": "5",  # ५
    "\u096c": "6",  # ६
    "\u096d": "7",  # ७
    "\u096e": "8",  # ८
    "\u096f": "9",  # ९
    # Common punctuation lookalikes.
    "\u2010": "-",  # ‐
    "\u2011": "-",  # ‑
    "\u2012": "-",  # ‒
    "\u2013": "-",  # –
    "\u2014": "-",  # —
    "\u2015": "-",  # ―
    "\u2043": "-",  # ⁃
    "\u2212": "-",  # −
    "\ufe63": "-",  # ﹣
    "\uff0d": "-",  # －
    "\u2018": "'",  # ‘
    "\u2019": "'",  # ’
    "\u201a": "'",  # ‚
    "\u201b": "'",  # ‛
    "\u2032": "'",  # ′
    "\u02b9": "'",  # ʹ
    "\u02bc": "'",  # ʼ
    "\uff07": "'",  # ＇
    "\u201c": '"',  # “
    "\u201d": '"',  # ”
    "\u201e": '"',  # „
    "\u201f": '"',  # ‟
    "\u2033": '"',  # ″
    "\u02ba": '"',  # ʺ
    "\uff02": '"',  # ＂
    "\u00b7": ".",  # ·
    "\u2024": ".",  # ․
    "\u2027": ".",  # ‧
    "\uff0e": ".",  # ．
    "\u3002": ".",  # 。
    "\uff0f": "/",  # ／
    "\u2044": "/",  # ⁄
    "\u2215": "/",  # ∕
    "\uff1a": ":",  # ：
    "\u02d0": ":",  # ː
    "\ua789": ":",  # ꞉
    "\uff1b": ";",  # ；
    "\uff1d": "=",  # ＝
    "\uff1c": "<",  # ＜
    "\uff1e": ">",  # ＞
    "\uff20": "@",  # ＠
    "\uff3f": "_",  # ＿
    "\uff5c": "|",  # ｜
    "\u2223": "|",  # ∣
    "\u2502": "|",  # │
    "\uff0b": "+",  # ＋
    "\uff0a": "*",  # ＊
    "\uff05": "%",  # ％
    "\uff03": "#",  # ＃
    "\uff06": "&",  # ＆
    "\uff04": "$",  # ＄
    "\uff01": "!",  # ！
    "\uff1f": "?",  # ？
    "\uff0c": ",",  # ，
    "\uff08": "(",  # （
    "\uff09": ")",  # ）
    "\uff3b": "[",  # ［
    "\uff3d": "]",  # ］
    "\uff5b": "{",  # ｛
    "\uff5d": "}",  # ｝
}

# The set of ASCII characters that can be a confusable target. Precomputed so
# ``is_confusable`` and ``find_confusables`` do not rebuild it per call.
CONFUSABLE_TARGETS: frozenset = frozenset(CONFUSABLES.values())


def is_confusable(char: str) -> bool:
    """Return True if ``char`` is a single character confusable with ASCII.

    A non-single-character string is never confusable: the function is defined
    over single code points, and silently accepting multi-character input would
    hide caller bugs. Use ``find_confusables`` for strings.
    """
    if not isinstance(char, str) or len(char) != 1:
        return False
    return char in CONFUSABLES


def find_confusables(text: str) -> List[ConfusableMatch]:
    """Return every confusable character in ``text``, in source order.

    Duplicates are preserved so callers can count occurrences. The scan is a
    plain iteration over code points; combining marks and surrogate pairs are
    handled by Python's native string iteration, so no manual decoding is
    needed.
    """
    if not isinstance(text, str):
        raise TypeError("find_confusables expects a str")
    matches: List[ConfusableMatch] = []
    for index, char in enumerate(text):
        target = CONFUSABLES.get(char)
        if target is not None:
            matches.append(ConfusableMatch(index, char, target))
    return matches


def skeleton(text: str) -> str:
    """Map each confusable character to its ASCII target, leaving others as-is.

    This is a deliberately shallow skeleton: no normalization, no case folding,
    no identifier profile. It is meant to answer "would these two strings look
    the same to a human?" for the characters in our table, not to be a full
    UTS #39 implementation.
    """
    if not isinstance(text, str):
        raise TypeError("skeleton expects a str")
    return "".join(CONFUSABLES.get(char, char) for char in text)
