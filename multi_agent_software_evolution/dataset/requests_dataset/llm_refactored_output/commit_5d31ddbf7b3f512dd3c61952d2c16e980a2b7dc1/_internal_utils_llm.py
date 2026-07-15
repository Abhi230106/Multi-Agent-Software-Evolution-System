from requests.compat import builtin_str

_VALID_HEADER_NAME_RE = re.compile(r"^[^:\s][^:\r\n]*$")
_VALID_HEADER_VALUE_RE = re.compile(r"^\S[^\r\n]*$|^$")

HEADER_VALIDATORS = {
    bytes: (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE),
    str: (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE),
}

def to_native_string(string, encoding="ascii"):
    """Convert a string to the native string type."""
    return string.encode(encoding).decode(encoding) if isinstance(string, builtin_str) else string

def is_ascii(u_string):
    """Check if a unicode string contains only ASCII characters."""
    assert isinstance(u_string, str)
    return u_string.encode("ascii", errors="ignore") == u_string