# ib36 (Base36 Identifier)

Reversible, stateless Base36 encoder and decoder that compacts 16-character researcher identifiers (ORCID format) into 6 lowercase alphanumeric characters (`0-9`, `a-z`), with visual symbol normalization for unambiguous handwriting and URLs.

> Independent project. Not affiliated with or endorsed by ORCID, Inc.

## How it works

1. **Input normalization:** Accepts standard Base36 (`0-9`, `a-z`, case-insensitive) as well as **URL-safe** and **handwriting-safe** visual symbols mapped to digits `0–9`.
2. **Validation:** Validates the optional 16th ISO/IEC 7064 MOD 11-2 check character (`0-9` or `X`) when provided and extracts the 15 base digits.
3. **Block mapping:** Maps the 15-digit value inside immutable reserved ranges into a continuous zero-based index.
4. **Encoding / Decoding:** Encodes that index in lowercase Base36 padded to 6 characters (`0-9`, `a-z`), or reverses the process to recover the exact 15 digits and recompute the official 16th check character.

### Visual symbol equivalence (0–9)

Conventional human-safe encodings (such as Base32) remove visually ambiguous characters like `0`, `1`, `o`, and `i`. However, removing just 4 characters from a 6-character code shrinks the keyspace from $36^6$ (`2,176,782,336`) to $32^6$ (`1,073,741,824`)—a **50.67% loss in capacity**—while still leaving other handwriting collisions unresolved (`2/Z`, `5/S`, `6/G/b`, `8/B`).

Instead of shrinking the alphabet, **ib36** preserves 100% of Base36 capacity by allowing any digit `0–9` to be written or typed using an unambiguous visual symbol:

| Digit | URL-safe symbol | Handwriting / visual symbol | Visual logic |
| :---: | :---: | :---: | :--- |
| `0` | `@` | `@` | Closed loop (distinct from `O`) |
| `1` | `-` | `-` | Single horizontal stroke (distinct from `I`, `l`) |
| `2` | `=` | `=` | Double horizontal stroke (distinct from `Z`) |
| `3` | `*` | `#` | Star / hash |
| `4` | `+` | `+` | Four-way cross |
| `5` | `$` | `$` | Distinct from `S` |
| `6` | `(` | `%` | Left curve / percent (distinct from `G`, `b`) |
| `7` | `_` | `^` | Baseline / caret |
| `8` | `&` | `&` | Double loop (distinct from `B`) |
| `9` | `)` | `?` | Right curve / hook (mirror of `6`) |

*(Silently accepted aliases: `~` for `1`, and `÷` for `6`.)*

### Compatibility rule

Existing block offsets are immutable and never reordered:

| Block | Start (15 digits) | End (15 digits) | Count |
| --- | --- | --- | --- |
| 1 | `000000015000000` | `000000035000000` | `20,000,001` |
| 2 | `000900000000000` | `000900100000000` | `1,000,000,001` |

Any future reserved range is appended to the end of `BLOCKS` so previously generated short codes never change. If total capacity exceeds `36^6` (`2,176,782,336`), new codes expand to 7 characters without altering existing 6-character codes.

## Repository contents

- `index.html` — Standalone browser converter (published via GitHub Pages at `ib36.github.io`) with individual copy buttons.
- `ib36.py` — Zero-dependency Python reference implementation with the same validation, normalization, and block rules.
- `favicon.svg` — Vector project icon (`#1D4ED8` circle with `36`).
- `CITATION.cff` — Citation metadata (CFF `1.2.0`, release `1.0.0`).
- `.zenodo.json` — Archival metadata for Zenodo releases.
- `LICENSE` — MIT License.

## Usage

### Browser converter

Open `ib36.github.io` and enter an identifier, a full URL, or a 6-character code (using digits or visual symbols). All output formats are computed locally in your browser with one-click copy buttons.

### Python module

```python
from ib36 import encode_id, decode_id

code = encode_id("0000-0002-1825-0097")
identifier = decode_id(code)
```

## Test vectors

| Example | Identifier | Canonical Base36 | URL-safe symbols |
| --- | --- | --- | --- |
| Block 1 start | `0000-0001-5000-0007` | `000000` | `@@@@@@` |
| Josiah Carberry | `0000-0002-1825-0097` | `042a7l` | `@+=a_l` |
| Check digit `X` | `0000-0002-9079-593X` | `08drvt` | `@&drvt` |
| Block 1 end | `0000-0003-5000-0001` | `0bwo3k` | `@bwo*k` |
| Block 2 start | `0009-0000-0000-0009` | `0bwo3l` | `@bwo*l` |
| Block 2 end | `0009-0010-0000-0003` | `1zg0ld` | `-zg@ld` |

## Citation

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25397625.svg)](https://doi.org/10.5281/zenodo.25397625)

See `CITATION.cff` and `.zenodo.json` for machine-readable citation metadata.

- All versions (Concept DOI): `10.5281/zenodo.25397624` (`10/r6b2`)
- Version `v1.0.0`: `10.5281/zenodo.25397625` (`10/r6b4`)

## License

MIT License. Copyright (c) 2026 IB36.

ORCID is a registered trademark of ORCID, Inc. This project is independent and not affiliated with or endorsed by ORCID, Inc.
