import re

from .compat import builtin_str

_VALID_HEADER_NAME_RE_BYTE = re.compile(rb"^[^:\s][^:\r\n]*$")
_VALID_HEADER_NAME_RE_STR = re.compile(r"^[^:\s][^:\r\n]*$")
_VALID_HEADER_VALUE_RE_BYTE = re.compile(rb"^\S[^\r\n]*$|^$")
_VALID_HEADER_VALUE_RE_STR = re.compile(r"^\S[^\r\n]*$|^$")

HEADER_VALIDATORS = {
    bytes: (_VALID_HEADER_NAME_RE_BYTE, _VALID_HEADER_VALUE_RE_BYTE),
    str: (_VALID_HEADER_NAME_RE_STR, _VALID_HEADER_VALUE_RE_STR),
}

def to_native_string(string, encoding="ascii"):
    """Converts a string to the native string type.

    Args:
        string (str or bytes): The input string.
        encoding (str, optional): The encoding to use for decoding. Defaults to "ascii".

    Returns:
        str: The converted string in the native string type.
    """
    if isinstance(string, builtin_str):
        return string
    return string.decode(encoding)

def unicode_is_ascii(u_string):
    """Checks if a Unicode string contains only ASCII characters.

    Args:
        u_string (str): The Unicode string to check.

    Returns:
        bool: True if the string is ASCII, False otherwise.
    """
    assert isinstance(u_string, str)
    try:
        u_string.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False