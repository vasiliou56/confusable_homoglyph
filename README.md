# confusable_homoglyph

Flags Unicode characters that visually resemble ASCII letters and digits, using a curated subset of the Unicode confusables table.

```python
from confusable_homoglyph import (
    ConfusableMatch,
    find_confusables,
    is_confusable,
    skeleton,
)

# A username that uses a Cyrillic 'а' (U+0430) instead of Latin 'a'.
username = "p\u0430ypal"

print(find_confusables(username))
# [ConfusableMatch(index=1, char='\u0430', target='a')]

print(is_confusable("\u0430"))
# True

print(is_confusable("a"))
# False

print(skeleton(username))
# 'paypal'
```

The public names are `CONFUSABLES` (the mapping), `CONFUSABLE_TARGETS` (a `frozenset` of its ASCII values), `ConfusableMatch` (a `NamedTuple` of `index`, `char`, `target`), `find_confusables`, `is_confusable`, and `skeleton`.

## Why this exists

Homoglyph attacks are cheap: swap one Latin letter in a domain or username for a Cyrillic or Greek lookalike and the result renders almost identically while comparing as a different string. A full UTS #39 implementation is large, drags in normalization tables, and is more than most callers need. This library ships a hand-curated subset of the confusables table in source, so it has no third-party dependencies and works offline. The trade-off is coverage: the table covers the lookalikes that show up in practice (Latin diacritics, Greek, Cyrillic, fullwidth forms, mathematical alphanumerics, digit-like scripts, punctuation) rather than every code point in the Unicode data file. If you need exhaustive coverage, use the full UTS #39 data; if you need a small dependency-free check, this is that.

## The awkward edge

`skeleton` is deliberately shallow. It only substitutes characters present in `CONFUSABLES`; it does not normalize, case-fold, or apply the identifier profile. So `skeleton("\u0430")` is `"a"`, but `skeleton("A")` is `"A"` and `skeleton("\u00c5")` is `"A"` while `skeleton("a")` is `"a"` — case is preserved for characters that are not themselves confusable. That means `skeleton("\u0430") != skeleton("A")` even though both look like letters. This is intentional: the function answers "which characters are lookalikes of ASCII?", not "are these two strings equivalent under UTS #39?".

`is_confusable` accepts only a single-character string. Passing `"ab"`, `""`, or a non-string returns `False` rather than raising, because the function is a predicate over code points. `find_confusables` and `skeleton` raise `TypeError` on non-string input, since there is no sensible silent fallback for a string operation.

## Performance

The window keeps a bounded buffer, so `push` is constant time and memory does not
grow with the length of the stream. `peak` and `trough` are linear in the window
size, which is the trade that keeps `push` cheap.

## Limitations

Values are coerced to floats, so very large integers lose precision. If you need
exact integer aggregates over a window, this is the wrong tool.

