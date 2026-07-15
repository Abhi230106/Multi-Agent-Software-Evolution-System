import re

from .compat import builtin_str

VALID_HEADER_NAME_RE = re.compile(r"^[^:\s][^:\r\n]*$")
VALID_HEADER_VALUE_RE = re.compile(r"^\S[^\r\n]*$|^$")

HEADER_VALIDATORS = {
    bytes: (VALID_HEADER_NAME_RE, VALID_HEADER_VALUE_RE),
    str: (VALID_HEADER_NAME_RE, VALID_HEADER_VALUE_RE),
}

def to_native_string(string, encoding="ascii"):
    if isinstance(string, builtin_str):
        return string
    return string.decode(encoding)

def unicode_is_ascii(u_string):
    assert isinstance(u_string, str)
    try:
        u_string.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False