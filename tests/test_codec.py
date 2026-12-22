import base64 as stdlib_base64

import pytest

from base64_lite_codec import Base64Error, decode, encode


class TestEncode:
    def test_empty_bytes_encode_to_empty_string(self):
        assert encode(b"") == ""

    def test_matches_a_known_value(self):
        assert encode(b"hello world") == "aGVsbG8gd29ybGQ="

    def test_three_byte_input_needs_no_padding(self):
        assert encode(b"abc") == "YWJj"

    def test_one_byte_input_gets_two_padding_characters(self):
        encoded = encode(b"a")
        assert encoded.endswith("==")
        assert len(encoded) == 4

    def test_two_byte_input_gets_one_padding_character(self):
        encoded = encode(b"ab")
        assert encoded.endswith("=")
        assert not encoded.endswith("==")
        assert len(encoded) == 4

    @pytest.mark.parametrize("length", range(0, 20))
    def test_matches_the_standard_library_for_many_lengths(self, length):
        data = bytes(range(length))
        assert encode(data) == stdlib_base64.b64encode(data).decode("ascii")


class TestDecode:
    def test_empty_string_decodes_to_empty_bytes(self):
        assert decode("") == b""

    def test_matches_a_known_value(self):
        assert decode("aGVsbG8gd29ybGQ=") == b"hello world"

    def test_length_not_a_multiple_of_four_raises(self):
        with pytest.raises(Base64Error):
            decode("abc")

    def test_padding_in_the_middle_of_input_raises(self):
        with pytest.raises(Base64Error):
            decode("ab=c")

    def test_invalid_character_raises(self):
        with pytest.raises(Base64Error):
            decode("ab!=")

    def test_three_padding_characters_raises(self):
        with pytest.raises(Base64Error):
            decode("a===")

    @pytest.mark.parametrize("length", range(0, 20))
    def test_matches_the_standard_library_for_many_lengths(self, length):
        data = bytes(range(length))
        encoded = stdlib_base64.b64encode(data).decode("ascii")
        assert decode(encoded) == data


class TestRoundTrip:
    @pytest.mark.parametrize("data", [b"", b"a", b"ab", b"abc", b"abcd", b"\x00\x01\x02\xff\xfe"])
    def test_encode_then_decode_recovers_the_original_bytes(self, data):
        assert decode(encode(data)) == data

    def test_round_trips_every_length_from_zero_to_fifty(self):
        for length in range(51):
            data = bytes((i * 37) % 256 for i in range(length))
            assert decode(encode(data)) == data
