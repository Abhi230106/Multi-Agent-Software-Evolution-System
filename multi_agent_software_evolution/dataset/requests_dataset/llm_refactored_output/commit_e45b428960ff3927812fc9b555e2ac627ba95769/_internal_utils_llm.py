import re

from .compat import builtin_str

_VALID_HEADER_NAME_RE = re.compile(r"^[^:\s][^:\r\n]*$")
_VALID_HEADER_VALUE_RE = re.compile(r"^\S[^\r\n]*$|^$")

HEADER_VALIDATORS_STR = (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE)
HEADER_VALIDATORS_BYTE = (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE)
HEADER_VALIDATORS = {
    bytes: HEADER_VALIDATORS_BYTE,
    str: HEADER_VALIDATORS_STR,
}

def to_native_string(string, encoding="ascii"):
    """Convert a string to the native string type, encoding and decoding where necessary."""
    if isinstance(string, builtin_str):
        return string
    return string.decode(encoding)

def unicode_is_ascii(u_string):
    """Check if a Unicode string contains only ASCII characters."""
    assert isinstance(u_string, str)
    try:
        u_string.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False