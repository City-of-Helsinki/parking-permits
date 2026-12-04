import json
import logging

import pytest

from parking_permits.log_formatters import GunicornAccessJsonFormatter


class _SafeAtoms(dict):
    def __getitem__(self, key):
        if key in self:
            return super().__getitem__(key)
        return "-"


def _access_atoms(request_header, response_header):
    return {
        "t": "[04/Dec/2026:18:00:00 +0000]",
        "U": "/api/events/",
        "q": "",
        "h": "10.0.0.1",
        "{x-forwarded-for}i": request_header,
        "{x-forwarded-for}o": response_header,
        "{x-request-id}o": "request-id",
        "u": "-",
        "B": "10",
        "L": "0.001",
        "s": "200",
        "{http_host}e": "api.example.test",
        "H": "HTTP/1.1",
        "m": "GET",
        "{content_length}e": "-",
        "{http_referer}e": "-",
        "a": "test-client",
    }


def _make_access_record(access_atoms):
    return logging.LogRecord(
        name="gunicorn.access",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="access",
        args=(access_atoms,),
        exc_info=None,
    )


@pytest.mark.parametrize(
    ("request_header", "response_header", "expected"),
    [
        ("203.0.113.20, 10.0.0.1", "-", "203.0.113.20, 10.0.0.1"),
        ("-", "203.0.113.20", "-"),
    ],
)
def test_gunicorn_formatter_logs_request_x_forwarded_for(
    request_header, response_header, expected
):
    record = _make_access_record(_access_atoms(request_header, response_header))

    formatted = json.loads(GunicornAccessJsonFormatter().format(record))

    assert formatted["x_forwarded_for"] == expected
    assert record.args["{x-forwarded-for}o"] == response_header


def test_gunicorn_formatter_preserves_safe_atoms_fallback():
    access_atoms = _SafeAtoms(_access_atoms("-", "-"))
    del access_atoms["{http_referer}e"]
    record = _make_access_record(access_atoms)

    formatted = json.loads(GunicornAccessJsonFormatter().format(record))

    assert formatted["http_referer"] == "-"
