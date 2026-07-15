import importlib
import sys
from collections.abc import Callable, Mapping, MutableMapping
from http.cookiejar import cookiejar as cookielib
from http.cookies import Morsel
from io import StringIO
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

_ver = sys.version_info

is_py2 = _ver[0] == 2
is_py3 = _ver[0] == 3

try:
    import simplejson as json
except ImportError:
    import json
    has_simplejson = False
else:
    from simplejson import JSONDecodeError
    has_simplejson = True

from collections import OrderedDict

builtin_str = str
str = str
bytes = bytes
basestring = (str, bytes)
numeric_types = (int, float)
integer_types = (int,)