from .compat import builtin_str

_VALID_HEADER_NAME_RE = re.compile(r"^[^:\s][^:\r\n]*$")
_VALID_HEADER_VALUE_RE = re.compile(r"^\S[^\r\n]*$|^$")

_HEADER_VALIDATORS = {
    bytes: (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE),
    str: (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE),
}

def to_native_string(s, encoding="ascii"):
    """Convert a string to the native string type, decoding if necessary."""
    return s.encode(encoding).decode() if not isinstance(s, builtin_str) else s

def is_ascii(u_string):
    """Check if a unicode string contains only ASCII characters."""
    try:
        u_string.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False