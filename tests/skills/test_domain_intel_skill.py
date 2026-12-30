"""CWE-295 regression: domain-intel availability probe verifies TLS by default."""

import importlib.util
import ssl
from pathlib import Path
from unittest.mock import MagicMock, patch

_SCRIPT = (
    Path(__file__).resolve().parents[2]
    / "optional-skills" / "research" / "domain-intel" / "scripts" / "domain_intel.py"
)
_spec = importlib.util.spec_from_file_location("domain_intel", _SCRIPT)
domain_intel = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(domain_intel)


def _run_check_available(wrap_side_effect=None):
    ctx = MagicMock()
    if wrap_side_effect is not None:
        ctx.wrap_socket.side_effect = wrap_side_effect
    else:
        ctx.wrap_socket.return_value.__enter__.return_value = MagicMock()
    with (
        patch.object(domain_intel.socket, "getaddrinfo", return_value=[]),
        patch.object(domain_intel.urllib.request, "urlopen", side_effect=OSError("offline")),
        patch.object(domain_intel.socket, "create_connection") as connect,
        patch.object(domain_intel.ssl, "create_default_context", return_value=ctx) as make_ctx,
    ):
        connect.return_value.__enter__.return_value = MagicMock()
        result = domain_intel.check_available("example.invalid")
    return result, ctx, make_ctx


def test_check_available_uses_verified_context():
    result, ctx, make_ctx = _run_check_available()

    make_ctx.assert_called_once_with()
    # The verified defaults must not be weakened after construction.
    assert ctx.check_hostname is not False
    assert ctx.verify_mode is not ssl.CERT_NONE
    assert result["signals"]["ssl_reachable"] is True
    assert result["signals"]["ssl_verified"] is True


def test_check_available_cert_failure_is_reachable_but_unverified():
    result, _ctx, _make_ctx = _run_check_available(
        wrap_side_effect=ssl.SSLCertVerificationError("self-signed certificate")
    )

    assert result["signals"]["ssl_reachable"] is True
    assert result["signals"]["ssl_verified"] is False
