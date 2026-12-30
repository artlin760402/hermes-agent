"""Email adapter TLS context selection: verified by default, custom CA, explicit opt-out."""
import ssl
from unittest.mock import patch

from plugins.platforms.email.adapter import _tls_context


def test_verified_by_default():
    ctx = _tls_context(True, "imap.example.com")
    assert ctx.verify_mode == ssl.CERT_REQUIRED
    assert ctx.check_hostname is True


def test_custom_ca_bundle_is_used():
    with patch("plugins.platforms.email.adapter.ssl.create_default_context") as make:
        _tls_context(True, "imap.example.com", "/etc/ssl/custom-ca.pem")
    make.assert_called_once_with(cafile="/etc/ssl/custom-ca.pem")


def test_ca_bundle_wins_over_verify_opt_out():
    with patch("plugins.platforms.email.adapter.ssl.create_default_context") as make:
        _tls_context(False, "127.0.0.1", "/etc/ssl/custom-ca.pem")
    make.assert_called_once_with(cafile="/etc/ssl/custom-ca.pem")


def test_unverified_only_on_explicit_opt_out():
    ctx = _tls_context(False, "127.0.0.1")
    assert ctx.verify_mode == ssl.CERT_NONE
    assert ctx.check_hostname is False
