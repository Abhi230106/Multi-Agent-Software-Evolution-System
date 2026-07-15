import importlib
import sys

# -------
# urllib3
# -------

from urllib3 import __version__ as urllib3_version
is_urllib3_1 = int(urllib3_version.split(".")[0]) == 1 if urllib3_version else True

# -------------------
# Character Detection
# -------------------

def _resolve_char_detection():
    """Find supported character detection libraries."""
    for lib in ("chardet", "charset_normalizer"):
        try:
            return importlib.import_module(lib)
        except ImportError:
            pass
    return None

chardet = _resolve_char_detection()

# -------
# Pythons
# -------

_ver = sys.version_info
is_py2 = _ver[0] == 2
is_py3 = _ver[0] == 3

try:
    import simplejson as json
except ImportError:
    import json
has_simplejson = 'simplejson' in globals()

JSONDecodeError = JSONDecodeError if has_simplejson else ValueError

# Keep OrderedDict for backwards compatibility.
from collections import OrderedDict
from collections.abc import Callable, Mapping, MutableMapping
from http import cookiejar as cookielib
from http.cookies import Morsel
from io import StringIO

# --------------
# Legacy Imports
# --------------
from urllib.parse import (
    quote,
    quote_plus,
    unquote,
    unquote_plus,
    urldefrag,
    urlencode,
    urljoin,
    urlparse,
    urlsplit,
    urlunparse,
)
from urllib.request import (
    getproxies,
    getproxies_environment,
    parse_http_list,
    proxy_bypass,
    proxy_bypass_environment,
)

builtin_str = str
str = str
bytes = bytes
basestring = (str, bytes)
numeric_types = (int, float)
integer_types = (int,)