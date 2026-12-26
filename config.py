"""
Root configuration shim for backward and cross-module compatibility.
Delegates directly to config.settings.
"""
from config.settings import settings, Config

__all__ = ["settings", "Config"]
