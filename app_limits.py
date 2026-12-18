"""Shared rate limiter, so router modules can apply the same limits as app.py."""

import os

from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

TRUST_PROXY = os.environ.get("CATHEDRAL_TRUST_PROXY", "0") == "1"


# When CATHEDRAL_TRUST_PROXY=1, read the real client IP from CF-Connecting-IP
# (set by Cloudflare). Without this, get_remote_address returns the CF edge IP
# so all users share the same rate-limit bucket and direct-to-origin hits
# bypass limits entirely. Only enable TRUST_PROXY if port 8000 is firewalled
# to Cloudflare IP ranges — otherwise CF-Connecting-IP is spoofable.
def get_client_ip(request: Request) -> str:
    if TRUST_PROXY:
        cf_ip = request.headers.get("CF-Connecting-IP")
        if cf_ip:
            return cf_ip
    return get_remote_address(request)


limiter = Limiter(key_func=get_client_ip)
