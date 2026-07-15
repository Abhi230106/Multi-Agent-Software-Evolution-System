"""
requests._internal_utils

Provides utility functions that are consumed internally by Requests which depend on extremely few external helpers (such as compat)
"""
import re

from .compat import builtin_str

_VALID_HEADER_NAME_RE = re.compile(rb"^[^:\s][^:\r\n]*$")
_VALID_HEADER_VALUE_RE = re.compile(r"^\S[^\r\n]*$|^$")

_HEADER_VALIDATORS = {
    bytes: (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE),
    str: (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE),
}

def to_native_string(string, encoding="ascii"):
    """Given a string object, regardless of type, returns a representation of that string in the native string type, encoding and decoding where necessary. This assumes ASCII unless told otherwise."""
    if isinstance(string, builtin_str):
        return string
    else:
        return string.decode(encoding)

def unicode_is_ascii(u_string):
    """Determine if unicode string only contains ASCII characters."""
    assert isinstance(u_string, str)
    try:
        u_string.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False