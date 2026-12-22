"""A Base64 encoder/decoder implemented from scratch."""

from .codec import Base64Error, decode, encode

__version__ = "0.1.0"

__all__ = ["Base64Error", "decode", "encode"]
