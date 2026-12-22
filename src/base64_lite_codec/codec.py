"""Base64 encoding and decoding implemented from scratch (no
`base64` module): bytes are grouped three at a time into 24 bits,
split into four 6-bit groups, and each 6-bit value mapped through
the standard alphabet - with '=' padding for the final, possibly
short, group."""

from __future__ import annotations

__all__ = ["Base64Error", "decode", "encode"]

_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
_CHAR_TO_VALUE = {char: index for index, char in enumerate(_ALPHABET)}


class Base64Error(ValueError):
    pass


def encode(data: bytes) -> str:
    output_chars = []
    # Three input bytes -> four output characters is the natural
    # unit (3 bytes = 24 bits = exactly four 6-bit groups), so the
    # data is walked in chunks of 3.
    for chunk_start in range(0, len(data), 3):
        chunk = data[chunk_start : chunk_start + 3]
        # Padding the chunk itself with zero bytes (not zero bits
        # scattered in by hand) up to a full 3 bytes makes the
        # bit-splitting arithmetic identical regardless of how many
        # real bytes are in this final chunk - the padding is
        # stripped back out afterward based on the chunk's real
        # (pre-padding) length instead.
        padded = chunk + b"\x00" * (3 - len(chunk))
        combined = (padded[0] << 16) | (padded[1] << 8) | padded[2]

        sextets = [
            (combined >> 18) & 0x3F,
            (combined >> 12) & 0x3F,
            (combined >> 6) & 0x3F,
            combined & 0x3F,
        ]
        chars = [_ALPHABET[s] for s in sextets]

        # A 1-byte final chunk only has enough real bits for 2
        # output characters (the other 2 become '=' padding); a
        # 2-byte final chunk has enough for 3.
        if len(chunk) == 1:
            chars[2] = "="
            chars[3] = "="
        elif len(chunk) == 2:
            chars[3] = "="

        output_chars.extend(chars)

    return "".join(output_chars)


def decode(text: str) -> bytes:
    if len(text) % 4 != 0:
        raise Base64Error(f"base64 input length must be a multiple of 4, got {len(text)}")

    # '=' padding, when present, may only appear as the final one or
    # two characters - never anywhere else, which would mean the
    # input was corrupted or truncated mid-stream rather than simply
    # ending.
    stripped = text.rstrip("=")
    padding_count = len(text) - len(stripped)
    if padding_count > 2 or "=" in stripped:
        raise Base64Error(f"invalid padding in base64 input: {text!r}")

    output_bytes = bytearray()
    for chunk_start in range(0, len(text), 4):
        group = text[chunk_start : chunk_start + 4]
        real_group = group.rstrip("=")
        group_padding = len(group) - len(real_group)

        try:
            values = [_CHAR_TO_VALUE[c] for c in real_group]
        except KeyError as exc:
            raise Base64Error(f"invalid base64 character: {exc.args[0]!r}") from exc

        # Missing trailing characters (due to padding) get treated
        # as 0 for the bit arithmetic, mirroring how encode() padded
        # with zero bytes - then only the bytes that correspond to
        # real (non-padding) input characters are kept.
        while len(values) < 4:
            values.append(0)

        combined = (
            (values[0] << 18) | (values[1] << 12) | (values[2] << 6) | values[3]
        )
        chunk_bytes = bytes([
            (combined >> 16) & 0xFF,
            (combined >> 8) & 0xFF,
            combined & 0xFF,
        ])

        bytes_to_keep = 3 - group_padding
        output_bytes.extend(chunk_bytes[:bytes_to_keep])

    return bytes(output_bytes)
