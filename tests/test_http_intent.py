"""HTTP intent server tests."""

import asyncio
from pathlib import Path
from unittest.mock import patch

import pytest
from flask import Flask

from wyoming.event import Event, async_read_event, async_write_event
from wyoming.handle import Handled, NotHandled
from wyoming.http import intent_server
from wyoming.intent import Intent, NotRecognized


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("event", "success"),
    [
        (NotHandled(text="").event(), False),
        (NotRecognized(text="Unknown command").event(), False),
        (Handled(text="Noon").event(), True),
        (Intent(name="GetTime").event(), True),
    ],
)
async def test_recognize_intent(
    event: Event, success: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Report whether the service recognized or handled the transcript."""

    async def respond(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        try:
            await async_read_event(reader)
            await async_write_event(event, writer)
        finally:
            writer.close()
            await writer.wait_closed()

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.argv", ["intent_server", "--uri", "unix:intent.sock"])
    with patch.object(Flask, "run", autospec=True) as run:
        intent_server.main()

    client = run.call_args.args[0].test_client()
    async with await asyncio.start_unix_server(respond, "intent.sock"):
        response = await asyncio.to_thread(
            client.post,
            "/api/recognize-intent",
            data="What time is it?",
            content_type="text/plain",
        )

    assert response.status_code == 200
    assert response.get_json() == {
        "success": success,
        "type": event.type,
        "result": event.data,
    }
