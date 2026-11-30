# -*- coding: utf-8 -*-
__author__ = "Paul Schifferer <dm@sweetrpg.com>"
"""test_write_routes_logging.py
Log output carries no account details.
"""

import logging
from unittest.mock import MagicMock, patch

import pytest

from sweetrpg_game_room_web.application.log_format import RedactingFormatter

from test_write_routes import app, client_mock  # noqa: F401 - shared fixtures

USER = {
    "sub": "sentinel-user",
    "email": "sentinel@example.invalid",
    "name": "Sentinel Name",
    "accessToken": "sentinel-token",
}
PATHS = [
    "/",
    "/library/",
    "/library/users/sentinel-user",
    "/library/default-visibility/preview",
    "/library/default-visibility",
    "/library/entries",
    "/library/entries/v1",
    "/library/entries/v1/visibility",
    "/library/entries/visibility/bulk",
    "/loans/",
    "/loans/new",
    "/loans/bulk",
    "/loans/l1/return",
    "/loans/l1",
    "/tables/",
    "/tables/t1",
    "/tables/t1/volumes",
    "/tables/t1/volumes/v1",
    "/wishlist/",
    "/wishlist/w1",
    "/wishlist/w1/visibility",
    "/wishlist/w1/entries",
    "/wishlist/w1/entries/v1",
]
FORM = {"_method": "DELETE", "volume_id": "v1", "volume_ids": "v1", "borrower_name": "b", "name": "n"}


def _failing_client():
    client = MagicMock()
    for method in (
        "get_library", "list_wishlists", "list_tables", "list_loans_lent", "list_loans_borrowed",
        "preview_library_default_visibility", "set_library_default_visibility", "set_library_entry_visibility",
        "add_library_entry", "remove_library_entry", "create_loan", "return_loan", "delete_loan", "get_table",
        "create_table", "delete_table", "update_table", "add_table_volume", "remove_table_volume",
        "get_wishlist", "create_wishlist", "delete_wishlist", "set_wishlist_visibility",
        "add_wishlist_entry", "remove_wishlist_entry",
    ):
        getattr(client, method).side_effect = Exception("boom")
    return client


def test_route_logs_carry_no_account_details(app, caplog):  # noqa: F811
    failing = _failing_client()
    for key in list(app.config):
        if app.config[key].__class__ is MagicMock:
            app.config[key] = failing
    caplog.set_level(logging.DEBUG)
    web = app.test_client()
    with patch(
        "sweetrpg_game_room_web.application.blueprints.shared_session.current_user", return_value=USER
    ):
        for path in PATHS:
            web.get(path)
            web.post(path, data=FORM)
        web.post("/library/entries", json={"volume_id": "v1"})

    ours = [r for r in caplog.records if r.levelno >= logging.INFO]
    assert any("Adding volume to library" in r.getMessage() for r in ours)
    for record in ours:
        written = record.getMessage() + repr({k: v for k, v in vars(record).items() if k != "exc_info"})
        assert not any(value in written for value in USER.values()), record.pathname


@pytest.mark.parametrize(
    "message",
    ["404 Client Error for url: http://api/users/abc-123/library", "path /users/abc-123?x=1", "'/users/abc-123'"],
)
def test_formatter_redacts_user_path_segments(message):
    record = logging.LogRecord("n", logging.ERROR, "f", 1, message, None, None)

    assert "abc-123" not in RedactingFormatter("%(message)s").format(record)


def test_formatter_redacts_tracebacks():
    try:
        raise ValueError("http://api/users/abc-123/tables")
    except ValueError as exc:
        record = logging.LogRecord("n", logging.ERROR, "f", 1, "failed", None, (type(exc), exc, exc.__traceback__))

    output = RedactingFormatter("%(message)s").format(record)

    assert "abc-123" not in output and "/users/<redacted>/tables" in output
