"""Regression tests for error descriptions returned by the API."""

from unittest.mock import patch

import httpx
import pytest

from chatwoot import AsyncChatwootClient, ChatwootClient
from chatwoot.exceptions import ChatwootAPIError


@pytest.mark.parametrize(
    ("payload", "expected"),
    [
        (
            {"error": "Specify search string with parameter q"},
            "Specify search string with parameter q",
        ),
        (
            {"description": "Description", "message": "Message", "error": "Error"},
            "Description",
        ),
        ({"message": "Message", "error": "Error"}, "Message"),
        ({"error": {"name": ["can't be blank"]}}, "Unknown error"),
        ({}, "Unknown error"),
    ],
)
def test_contact_search_error_description(base_url, api_token, payload, expected):
    transport = httpx.MockTransport(lambda request: httpx.Response(422, json=payload))
    http_client = httpx.Client(base_url=base_url, transport=transport)
    with patch("chatwoot._http.httpx.Client", return_value=http_client):
        with ChatwootClient(base_url, api_token) as client:
            with pytest.raises(ChatwootAPIError) as exc_info:
                client.contacts.search(account_id=1, query="")

    assert exc_info.value.status_code == 422
    assert exc_info.value.description == expected


@pytest.mark.asyncio
async def test_async_contact_search_error_description(base_url, api_token):
    transport = httpx.MockTransport(
        lambda request: httpx.Response(
            422, json={"error": "Specify search string with parameter q"}
        )
    )
    http_client = httpx.AsyncClient(base_url=base_url, transport=transport)
    with patch("chatwoot._http.httpx.AsyncClient", return_value=http_client):
        async with AsyncChatwootClient(base_url, api_token) as client:
            with pytest.raises(ChatwootAPIError) as exc_info:
                await client.contacts.search(account_id=1, query="")

    assert exc_info.value.status_code == 422
    assert exc_info.value.description == "Specify search string with parameter q"
