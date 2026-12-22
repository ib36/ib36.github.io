# ib36 (Base36 Identifier)

Reversible, stateless Base36 encoder and decoder that compacts 16-character researcher identifiers (ORCID format) into 6 lowercase alphanumeric characters (`0-9`, `a-z`), with optional alternative symbols for digits, for anyone who needs to type or handwrite codes without ambiguity.

> Independent project. Not affiliated with or endorsed by ORCID, Inc.

## Why this exists

DOIs have a short form: the DOI `10.5281/zenodo.25397624` can also be written as `10/r6b2` (shortDOI). An ORCID iD, which also identifies things that get cited, has no short form: ORCID's display guidelines ask for the full 16-character iD. ib36 explores what a short form of an ORCID iD could look like: 6 characters that map back to the exact identifier, with no database and no service.

An ib36 code is an auxiliary alias, useful where space or typing effort matters. It does not replace the iD: the full iD remains the official form, and every code resolves back to it.

## How it works

1. **Input normalization:** Accepts standard Base36 (`0-9`, `a-z`, case-insensitive) as well as alternative typed and handwriting symbols mapped to digits `0–9`.
2. **Validation:** Validates the optional 16th ISO/IEC 7064 MOD 11-2 check character (`0-9` or `X`) when provided and extracts the 15 base digits.
3. **Block mapping:** Maps the 15-digit value inside immutable reserved ranges into a continuous zero-based index.
4. **Encoding / Decoding:** Encodes that index in lowercase Base36 padded to 6 characters (`0-9`, `a-z`), or reverses the process to recover the exact 15 digits and recompute the official 16th check character.

### Why not simply remove the confusing characters?

Many encodings drop characters that look alike. Two problems appear.

**1. There is no common criterion.** Each scheme removes a different set:

| Scheme | Symbols | Digits removed | Letters removed |
| --- | :---: | --- | --- |
| Base32 (RFC 4648) | 32 | `0` `1` `8` `9` | none |
| Crockford Base32 | 32 | none | `I` `L` `O` `U` |
| Bech32 | 32 | `1` | `b` `i` `o` |
| z-base-32 | 32 | `0` `2` | `l` `v` |
| Base58 | 58 | `0` | `I` `O` `l` |

No two schemes remove the same set. Together they discard half of the digits (`0`, `1`, `2`, `8`, `9`) and six letters (`b`, `i`, `l`, `o`, `u`, `v`). Yet none of them removes the pair `5`/`S`, which many people confuse when handwriting.

**2. Every removed character costs combinations, and the cost grows with the length of the code.** With an alphabet of `k` symbols taken from the 36 of Base36, a code of `L` characters keeps `(k/36)^L` of the combinations:

| Alphabet | 6 characters | 7 characters | 8 characters |
| --- | :---: | :---: | :---: |
| 32 symbols (4 removed) | 49.3% kept | 43.8% kept | 39.0% kept |
| 27 symbols (9 removed) | 17.8% kept | 13.3% kept | 10.0% kept |

For example, an alphabet of 27 symbols loses 86.7% of the combinations at 7 characters and 90.0% at 8.

Capacity is not what limits ib36 itself: the two reserved ORCID blocks hold `120,000,002` identifiers, out of the `2,176,782,336` codes available with 6 characters. The argument is about identifiers where every combination counts, and about the lack of a shared criterion.

### Visual symbol equivalence (0–9)

Instead of shrinking the alphabet, **ib36** keeps all 36 characters and lets anyone who needs it write any digit `0–9` with an unambiguous symbol:

| Digit | Typed symbol | Handwriting symbol | Visual logic |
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

These symbols are a convenience for typing and handwriting. The characters `@ = + * $ & ( )` are not URL-unreserved characters, so in links use the plain Base36 code.

### Compatibility rule

Existing block offsets are immutable and never reordered. Version `1.0.1` corrected the size of Block 2 (it covered `1,000,000,001` values instead of the `100,000,001` of ORCID's published range, `0009-0000-0000-0000` to `0009-0010-0000-0000`); no code generated for an official ORCID iD changed.

| Block | Start (15 digits) | End (15 digits) | Count |
| --- | --- | --- | --- |
| 1 | `000000015000000` | `000000035000000` | `20,000,001` |
| 2 | `000900000000000` | `000900100000000` | `100,000,001` |

Any future reserved range is appended to the end of `BLOCKS` so previously generated short codes never change. If total capacity exceeds `36^6` (`2,176,782,336`), new codes expand to 7 characters without altering existing 6-character codes.

## Repository contents

- `index.html` — Standalone browser converter (published via GitHub Pages at `ib36.github.io`) with individual copy buttons.
- `ib36.py` — Zero-dependency Python reference implementation with the same validation, normalization, and block rules.
- `favicon.svg` — Vector project icon (`#1D4ED8` circle with `36`).
- `CITATION.cff` — Citation metadata (CFF `1.2.0`, release `1.0.1`).
- `.zenodo.json` — Archival metadata for Zenodo releases.
- `LICENSE` — MIT License.

## Usage

### Browser converter

Open `ib36.github.io` and enter an identifier, a full URL, or a 6-character code (using digits or alternative symbols). All output formats are computed locally in your browser with one-click copy buttons.

### Python module

```python
from ib36 import encode_id, decode_id

code = encode_id("0000-0002-1825-0097")
identifier = decode_id(code)
```

## Test vectors

| Example | Identifier | Canonical Base36 | Alternative symbols |
| --- | --- | --- | --- |
| Block 1 start | `0000-0001-5000-0007` | `000000` | `@@@@@@` |
| Josiah Carberry | `0000-0002-1825-0097` | `042a7l` | `@+=a_l` |
| Check digit `X` | `0000-0002-9079-593X` | `08drvt` | `@&drvt` |
| Block 1 end | `0000-0003-5000-0001` | `0bwo3k` | `@bwo*k` |
| Block 2 start | `0009-0000-0000-0009` | `0bwo3l` | `@bwo*l` |
| Block 2 end | `0009-0010-0000-0003` | `1zg0ld` | `-zg@ld` |

## Changelog

### 1.0.1

- Fixed: Block 2 covered `1,000,000,001` values instead of the `100,000,001` of ORCID's published range. Codes for official iDs are unchanged; identifiers outside the official ranges are now rejected.
- Fixed (Python): the handwriting symbols for `8` and `9` were swapped in `to_paper_symbols`. They now match the table above and the browser converter.
- Changed: the typed symbol set is now called "alternative symbols" (`to_alt_symbols` in Python; `to_url_symbols` remains as an alias).
- Docs: added the motivation, and the comparison with schemes that remove characters.

### 1.0.0

- First release.

## Citation

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25509875.svg)](https://doi.org/10.5281/zenodo.25509875)

See `CITATION.cff` and `.zenodo.json` for machine-readable citation metadata.

- All versions (Concept DOI): `10.5281/zenodo.25397624` (`10/r6b2`)
- Version `v1.0.1`: `10.5281/zenodo.25509875` (`10/r6pt`)
- Version `v1.0.0`: `10.5281/zenodo.25397625` (`10/r6b4`)

## License

MIT License. Copyright (c) 2026 IB36.

ORCID is a registered trademark of ORCID, Inc. This project is independent and not affiliated with or endorsed by ORCID, Inc.
