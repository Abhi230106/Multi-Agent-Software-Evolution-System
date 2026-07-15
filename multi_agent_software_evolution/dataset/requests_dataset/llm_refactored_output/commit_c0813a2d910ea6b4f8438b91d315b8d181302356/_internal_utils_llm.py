import re

from .compat import builtin_str

VALID_HEADER_NAME_RE = re.compile(r"^[^:\s][^:\r\n]*$")
VALID_HEADER_VALUE_RE = re.compile(r"^\S[^\r\n]*$|^$")

HEADER_VALIDATORS = {
    bytes: (VALID_HEADER_NAME_RE, VALID_HEADER_VALUE_RE),
    str: (VALID_HEADER_NAME_RE, VALID_HEADER_VALUE_RE),
}

def to_native_string(string, encoding="ascii"):
    """Given a string object, regardless of type, returns a representation of
    that string in the native string type, encoding and decoding where
    necessary. This assumes ASCII unless told otherwise.
    """
    return string.decode(encoding) if not isinstance(string, builtin_str) else string

def unicode_is_ascii(u_string):
    """Determine if unicode string only contains ASCII characters.

    :param str u_string: unicode string to check. Must be unicode
        and not Python 2 `str`.
    :rtype: bool
    """
    return all(ord(char) < 128 for char in u_string)