import time
import requests

_original_get = requests.get

def slow_get(url, *args, **kwargs):
    # Wikimedia throttles automated thumbnail bursts. Request the original
    # file and space requests so every embedded image is a real photograph.
    time.sleep(6)
    if 'commons.wikimedia.org/wiki/Special:Redirect/file/' in url:
        url = url.split('?width=')[0]
    headers = dict(kwargs.pop('headers', {}) or {})
    headers['User-Agent'] = 'QuimicaGuaiuba-ChinaGuide/1.0 (business travel document; contact via GitHub repository)'
    kwargs['headers'] = headers
    kwargs['timeout'] = max(int(kwargs.get('timeout', 60)), 90)
    return _original_get(url, *args, **kwargs)

requests.get = slow_get

import build_china_guide  # noqa: E402,F401
