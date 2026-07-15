"""
requests._internal_utils
~~~~~~~~~~~~~~

Provides utility functions that are consumed internally by Requests
which depend on extremely few external helpers (such as compat)
"""

import re

from .compat import builtin_str

_VALID_HEADER_NAME_RE = {
    bytes: re.compile(rb"^[^:\s][^:\r\n]*$"),
    str: re.compile(r"^[^:\s][^:\r\n]*$")
}

_VALID_HEADER_VALUE_RE = {
    bytes: re.compile(rb"^\S[^\r\n]*$|^%"),
    str: re.compile(r"^\S[^\r\n]*$|^%")
}

HEADER_VALIDATORS = {
    bytes: (_VALID_HEADER_NAME_RE[bytes], _VALID_HEADER_VALUE_RE[bytes]),
    str: (_VALID_HEADER_NAME_RE[str], _VALID_HEADER_VALUE_RE[str]),
}

def to_native_string(string, encoding="ascii"):
    """Given a string object, regardless of type, returns a representation of
    that string in the native string type, encoding and decoding where
    necessary. This assumes ASCII unless told otherwise.
    """
    if isinstance(string, builtin_str):
        return string
    return string.decode(encoding)

def unicode_is_ascii(u_string):
    """Determine if unicode string only contains ASCII characters.

    :param str u_string: unicode string to check. Must be unicode
        and not Python 2 `str`.
    :rtype: bool
    """
    assert isinstance(u_string, str)
    return u_string.encode("ascii", errors="ignore") == u_string.encode("ascii")