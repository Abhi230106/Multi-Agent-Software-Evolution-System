from .compat import builtin_str

_VALID_HEADER_NAME_RE_BYTE = re.compile(rb"^[^:\s][^:\r\n]*$")
_VALID_HEADER_NAME_RE_STR = re.compile(r"^[^:\s][^:\r\n]*$")
_VALID_HEADER_VALUE_RE_BYTE = re.compile(rb"^\S[^\r\n]*$|^$")
_VALID_HEADER_VALUE_RE_STR = re.compile(r"^\S[^\r\n]*$|^$")

HEADER_VALIDATORS = {
    bytes: (_VALID_HEADER_NAME_RE_BYTE, _VALID_HEADER_VALUE_RE_BYTE),
    str: (_VALID_HEADER_NAME_RE_STR, _VALID_HEADER_VALUE_RE_STR),
}

def to_native_string(string, encoding="ascii"):
    """Converts a string to the native string type, encoding and decoding where necessary."""
    if isinstance(string, builtin_str):
        return string
    return string.decode(encoding)

def unicode_is_ascii(u_string: str) -> bool:
    """Check if a unicode string only contains ASCII characters."""
    try:
        u_string.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False