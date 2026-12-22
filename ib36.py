# SPDX-License-Identifier: MIT
"""Reversible, stateless Base36 encoder/decoder for ORCID identifiers."""

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"
BASE = 36
MIN_CAP = BASE**6
BLOCKS = [
    (15_000_000, 35_000_000),
    (900_000_000_000, 900_100_000_000),
]

SYMBOL_TO_DIGIT = str.maketrans(
    {
        "@": "0",
        "-": "1",
        "~": "1",
        "=": "2",
        "*": "3",
        "#": "3",
        "+": "4",
        "$": "5",
        "(": "6",
        "%": "6",
        "÷": "6",
        "_": "7",
        "^": "7",
        "&": "8",
        ")": "9",
        "?": "9",
    }
)

DIGIT_TO_ALT_SYMBOL = str.maketrans("0123456789", "@-=*+$(_&)")
DIGIT_TO_URL_SYMBOL = DIGIT_TO_ALT_SYMBOL  # backward-compatible name (v1.0.0)
DIGIT_TO_PAPER_SYMBOL = str.maketrans("0123456789", "@-=#+$%^&?")


def normalize_code(code: str) -> str:
    """Normalize alternative symbols and case into canonical lowercase Base36."""
    return code.strip().lower().translate(SYMBOL_TO_DIGIT)


def to_alt_symbols(code: str, uppercase: bool = False) -> str:
    """Convert digits 0-9 in a Base36 code into the alternative typed symbols."""
    canonical = normalize_code(code)
    result = canonical.translate(DIGIT_TO_ALT_SYMBOL)
    return result.upper() if uppercase else result


to_url_symbols = to_alt_symbols  # backward-compatible name (v1.0.0)


def to_paper_symbols(code: str) -> str:
    """Convert digits 0-9 into handwriting symbols and uppercase letters."""
    canonical = normalize_code(code)
    return canonical.translate(DIGIT_TO_PAPER_SYMBOL).upper()


def iso7064_mod11_2(digits15: str) -> str:
    """Compute the 16th ORCID check character (0-9 or X)."""
    total = 0
    for ch in digits15:
        total = (total + int(ch)) * 2
    result = (12 - (total % 11)) % 11
    return "X" if result == 10 else str(result)


def encode_id(value: str) -> str:
    """Encode an ORCID identifier or URL into a 6+ char lowercase Base36 code."""
    slash = chr(47)
    raw = (
        value.replace(f"https:{slash}{slash}orcid.org{slash}", "")
        .replace(f"http:{slash}{slash}orcid.org{slash}", "")
        .replace(f"https:{slash}{slash}orcid.org", "")
        .replace(f"http:{slash}{slash}orcid.org", "")
        .replace("-", "")
        .strip()
        .upper()
    )
    if len(raw) not in (15, 16) or not raw[:15].isdigit():
        raise ValueError("Invalid identifier format.")
    digits15 = raw[:15]
    if len(raw) == 16:
        expected = iso7064_mod11_2(digits15)
        if raw[15] != expected:
            raise ValueError(f"Invalid check character (expected {expected}).")

    n = int(digits15)
    offset = 0
    for start, end in BLOCKS:
        if start <= n <= end:
            idx = offset + (n - start)
            break
        offset += end - start + 1
    else:
        raise ValueError("Identifier is outside the registered blocks.")

    val = idx
    chars = []
    while val > 0:
        val, rem = divmod(val, BASE)
        chars.append(ALPHABET[rem])
    code = "".join(reversed(chars)) or "0"
    return code.rjust(6, "0") if idx < MIN_CAP else code


def decode_id(code: str, as_url: bool = False) -> str:
    """Decode a Base36 or alternative-symbol short code back to a 16-char identifier."""
    clean = normalize_code(code)
    if len(clean) < 6 or any(ch not in ALPHABET for ch in clean):
        raise ValueError("Invalid short code.")

    idx = 0
    for ch in clean:
        idx = idx * BASE + ALPHABET.index(ch)

    offset = 0
    for start, end in BLOCKS:
        size = end - start + 1
        if idx < offset + size:
            n = start + (idx - offset)
            break
        offset += size
    else:
        raise ValueError("Index is outside the registered blocks.")

    digits15 = f"{n:015d}"
    full = digits15 + iso7064_mod11_2(digits15)
    formatted = f"{full[0:4]}-{full[4:8]}-{full[8:12]}-{full[12:16]}"
    slash = chr(47)
    return f"https:{slash}{slash}orcid.org{slash}{formatted}" if as_url else formatted


encode_orcid = encode_id
decode_orcid = decode_id


if __name__ == "__main__":
    sample = "0000-0002-1825-0097"  # Josiah Carberry
    short = encode_id(sample)
    alt_sym = to_alt_symbols(short)
    paper_sym = to_paper_symbols(short)
    assert decode_id(short) == sample
    assert decode_id(alt_sym) == sample
    assert decode_id(paper_sym) == sample
    print(f"{sample} -> {short} | Alt: {alt_sym} | Paper: {paper_sym}")
