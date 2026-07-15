import re

from .compat import builtin_str

VALID_HEADER_NAME_RE = re.compile(r"^[^:\s][^:\r\n]*$")
VALID_HEADER_VALUE_RE = re.compile(r"^\S[^\r\n]*$|^$")

HEADER_VALIDATORS = {
    bytes: (VALID_HEADER_NAME_RE, VALID_HEADER_VALUE_RE),
    str: (VALID_HEADER_NAME_RE, VALID_HEADER_VALUE_RE),
}

def to_native_string(s, encoding="ascii"):
    """Convert a string to the native string type, encoding and decoding where necessary. This assumes ASCII unless told otherwise."""
    if isinstance(s, builtin_str):
        return s
    return s.decode(encoding)

def is_ascii(u_string):
    """Determine if a unicode string contains only ASCII characters."""
    try:
        u_string.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False