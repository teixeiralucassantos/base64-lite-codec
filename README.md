# base64-lite-codec

A Base64 encoder and decoder implemented entirely from scratch - no
`base64` module - matching Python's own standard-library output
byte for byte.

## Decisions worth knowing

- **Each 3-byte input chunk is padded with zero bytes up to a full 3
  bytes before any bit arithmetic, rather than special-casing the
  shift/mask logic for a short final chunk.** The real (pre-padding)
  chunk length then decides afterward how many of the four output
  characters get replaced with `=` padding. This keeps the bit
  splitting identical in every case and pushes the one genuinely
  different piece of logic (how much padding to emit) into a single,
  separate, easy-to-check step.
- **Decoding mirrors that exact same idea in reverse**: missing
  trailing characters (due to `=` padding) are treated as value 0
  for the bit arithmetic, then only the bytes that correspond to
  real, non-padding input characters are kept from the decoded
  3-byte group.
- **Decoding validates strictly rather than best-effort**: input
  length must be a multiple of 4, `=` padding may only appear as the
  final one or two characters (never in the middle, which would mean
  truncated or corrupted input), and any character outside the
  standard alphabet is a hard error naming the bad character.

## Usage

```python
from base64_lite_codec import encode, decode

encode(b"hello world")          # "aGVsbG8gd29ybGQ="
decode("aGVsbG8gd29ybGQ=")      # b"hello world"
```

## Tests

`pytest` (58 tests, many parametrized across input lengths 0-19)
plus an end-to-end demo: encoding/decoding a realistic binary blob
and a UTF-8 text payload, a 300-length cross-check against Python's
own `base64` module (0 mismatches), and confirming every tested
malformed input is rejected.

- `test_matches_the_standard_library_for_many_lengths` (on both
  encode and decode) is the core regression coverage, parametrized
  across every remainder case (0, 1, 2 bytes left over in the final
  chunk).
- The demo's 300-length sweep is a larger-scale version of that same
  cross-check.

## Known limitations

- Only the standard `+`/`/` alphabet is implemented - no URL-safe
  (`-`/`_`) variant.
- No streaming API: `encode`/`decode` each take and return a
  complete, already-in-memory `bytes`/`str` value.
