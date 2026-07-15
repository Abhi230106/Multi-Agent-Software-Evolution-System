import re

from .compat import builtin_str

_VALID_HEADER_NAME_RE = re.compile(r"^[^:\s][^:\r\n]*$")
_VALID_HEADER_VALUE_RE = re.compile(r"^\S[^\r\n]*$|^$")

HEADER_VALIDATORS = {
    bytes: (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE),
    str: (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE),
}

def to_native_string(string, encoding="ascii"):
    """Converts a string to the native string type, encoding and decoding where necessary. This assumes ASCII unless told otherwise."""
    if isinstance(string, builtin_str):
        return string
    return string.decode(encoding)

def is_ascii(s):
    """Determine if a string only contains ASCII characters."""
    try:
        s.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False