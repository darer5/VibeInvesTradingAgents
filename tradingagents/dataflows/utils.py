from __future__ import annotations

import os
import re
import json
import pandas as pd
from datetime import date, timedelta, datetime
from typing import Annotated
import contextlib
import urllib.request
import requests
import requests.utils
import requests.sessions
import ssl
from unittest.mock import patch

try:
    import urllib3
except ImportError:
    try:
        from requests.packages import urllib3
    except ImportError:
        urllib3 = None

@contextlib.contextmanager
def no_proxy_session():
    """Context manager to force requests and urllib to bypass proxies.

    This unsets proxy environment variables and monkey-patches requests/urllib
    to ensure no proxy is used for domestic data fetching.
    It also relaxes SSL security levels to handle older Chinese financial servers.
    """
    proxy_vars = [
        "http_proxy",
        "https_proxy",
        "all_proxy",
        "ALL_PROXY",
        "HTTP_PROXY",
        "HTTPS_PROXY",
    ]
    saved_proxies = {var: os.environ.get(var) for var in proxy_vars if var in os.environ}

    # 1. Temporarily unset environment variables
    for var in proxy_vars:
        os.environ.pop(var, None)

    # 2. Patch requests.Session.request
    original_request = requests.Session.request

    def patched_request(self, method, url, **kwargs):
        # Force empty proxies in request and temporarily clear session proxies
        kwargs["proxies"] = {}
        old_session_proxies = getattr(self, "proxies", {})
        self.proxies = {}
        try:
            return original_request(self, method, url, **kwargs)
        finally:
            self.proxies = old_session_proxies

    # 3. Patch urllib.request.urlopen
    original_urlopen = urllib.request.urlopen

    def patched_urlopen(
        url,
        data=None,
        timeout=urllib.request.socket._GLOBAL_DEFAULT_TIMEOUT,
        *,
        cafile=None,
        capath=None,
        cadefault=False,
        context=None,
    ):
        # Create an opener without proxies
        # If context is not provided, use one with relaxed security level
        if context is None:
            context = ssl.create_default_context()
            try:
                context.set_ciphers("DEFAULT@SECLEVEL=1")
            except Exception:
                pass

        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        return opener.open(url, data, timeout)

    # 4. Handle SSL compatibility
    original_create_default_context = ssl.create_default_context

    def patched_create_default_context(*args, **kwargs):
        ctx = original_create_default_context(*args, **kwargs)
        try:
            ctx.set_ciphers("DEFAULT@SECLEVEL=1")
        except Exception:
            pass
        return ctx

    original_ciphers = None
    if urllib3:
        try:
            original_ciphers = urllib3.util.ssl_.DEFAULT_CIPHERS
            urllib3.util.ssl_.DEFAULT_CIPHERS += ":HIGH:!DH:!aNULL:DEFAULT@SECLEVEL=1"
        except Exception:
            pass

    # 5. Define robust module-level monkey patches to handle direct imports
    saved_attrs = {}
    patch_targets = [
        (urllib.request, "getproxies"),
        (requests.utils, "getproxies"),
        (requests.utils, "get_environ_proxies"),
        (requests.sessions, "get_environ_proxies"),
    ]
    
    for module, attr in patch_targets:
        if hasattr(module, attr):
            saved_attrs[(module, attr)] = getattr(module, attr)
            setattr(module, attr, lambda *args, **kwargs: {})

    # 6. Patch everything
    try:
        with patch("requests.Session.request", new=patched_request), patch(
            "urllib.request.urlopen", new=patched_urlopen
        ), patch("ssl.create_default_context", new=patched_create_default_context):
            yield
    finally:
        # Restore robust monkey patches
        for (module, attr), orig_func in saved_attrs.items():
            setattr(module, attr, orig_func)

        # Restore environment variables
        for var, value in saved_proxies.items():
            os.environ[var] = value

        # Restore SSL ciphers
        if original_ciphers and urllib3:
            try:
                urllib3.util.ssl_.DEFAULT_CIPHERS = original_ciphers
            except Exception:
                pass

SavePathType = Annotated[str, "File path to save data. If None, data is not saved."]

# Tickers can contain letters, digits, dot, dash, underscore, and caret
# (for index symbols like ^GSPC). Anything else is rejected so the value
# never escapes a containing directory when interpolated into a path.
_TICKER_PATH_RE = re.compile(r"^[A-Za-z0-9._\-\^]+$")


def safe_ticker_component(value: str, *, max_len: int = 32) -> str:
    """Validate ``value`` is safe to interpolate into a filesystem path.

    Tickers come from user CLI input or from LLM tool calls, both of which
    can be influenced by attacker-controlled content (e.g. prompt injection
    embedded in fetched news). Without validation, a value like
    ``"../../../etc/foo"`` flows into ``os.path.join`` / ``Path /`` and
    escapes the configured cache, checkpoint, or results directory.

    Returns ``value`` unchanged when it matches the allowed pattern; raises
    ``ValueError`` otherwise.
    """
    if not isinstance(value, str) or not value:
        raise ValueError(f"ticker must be a non-empty string, got {value!r}")
    if len(value) > max_len:
        raise ValueError(f"ticker exceeds {max_len} chars: {value!r}")
    if not _TICKER_PATH_RE.fullmatch(value):
        raise ValueError(
            f"ticker contains characters not allowed in a filesystem path: {value!r}"
        )
    # The regex above allows '.', so values like '.', '..', '...' would pass,
    # and as a path component they traverse the parent directory. Reject any
    # value that's only dots.
    if set(value) == {"."}:
        raise ValueError(f"ticker cannot consist solely of dots: {value!r}")
    return value


def save_output(data: pd.DataFrame, tag: str, save_path: SavePathType = None) -> None:
    if save_path:
        data.to_csv(save_path, encoding="utf-8")
        print(f"{tag} saved to {save_path}")


def get_current_date():
    return date.today().strftime("%Y-%m-%d")


def decorate_all_methods(decorator):
    def class_decorator(cls):
        for attr_name, attr_value in cls.__dict__.items():
            if callable(attr_value):
                setattr(cls, attr_name, decorator(attr_value))
        return cls

    return class_decorator


def get_next_weekday(date):

    if not isinstance(date, datetime):
        date = datetime.strptime(date, "%Y-%m-%d")

    if date.weekday() >= 5:
        days_to_add = 7 - date.weekday()
        next_weekday = date + timedelta(days=days_to_add)
        return next_weekday
    else:
        return date
