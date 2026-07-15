from typing import Union
import re

from .compat import builtin_str

_VALID_HEADER_NAME_RE = re.compile(r"^[^:\s][^:\r\n]*$")
_VALID_HEADER_VALUE_RE = re.compile(r"^\S[^\r\n]*$|^$")

HEADER_VALIDATORS: dict[Union[type[str], type[bytes]], tuple[re.Pattern, re.Pattern]] = {
    str: (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE),
    bytes: (_VALID_HEADER_NAME_RE, _VALID_HEADER_VALUE_RE),
}

def to_native_string(string: Union[str, bytes], encoding: str = "ascii") -> Union[str, bytes]:
    """Converts a string to the native string type, encoding and decoding where necessary."""
    if isinstance(string, builtin_str):
        return string
    return string.decode(encoding)

def is_ascii(u_string: str) -> bool:
    """Check if a unicode string contains only ASCII characters."""
    try:
        u_string.encode("ascii")
        return True
    except UnicodeEncodeError:
        return False