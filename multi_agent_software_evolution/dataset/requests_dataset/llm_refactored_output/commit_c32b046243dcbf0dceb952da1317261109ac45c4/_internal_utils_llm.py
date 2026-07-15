"""
requests._internal_utils
~~~~~~~~~~~~~~

Provides utility functions consumed internally by Requests,
with minimal external dependencies.
"""

import re

from .compat import builtin_str

_VALID_HEADER_NAME_RE = (re.compile(rb"^[^:\s][^:\r\n]*$"), re.compile(r"^[^:\s][^:\r\n]*$"))
_VALID_HEADER_VALUE_RE = (re.compile(rb"^\S[^\r\n]*$|^$"), re.compile(r"^\S[^\r\n]*$|^$"))

HEADER_VALIDATORS = {
    bytes: _VALID_HEADER_NAME_RE,
    str: _VALID_HEADER_VALUE_RE,
}

def to_native_string(string, encoding="ascii"):
    """Convert a string to the native string type, encoding and decoding if necessary.
    Assumes ASCII unless otherwise specified."""
    if isinstance(string, builtin_str):
        return string
    return string.decode(encoding)

def is_ascii(u_string):
    """Check if a unicode string contains only ASCII characters.

    :param str u_string: The unicode string to check. Must be a Python 3 `str`.
    :return: True if the string is ASCII, False otherwise.
    :rtype: bool
    """
    assert isinstance(u_string, str)
    try:
        u_string.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False