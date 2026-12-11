"""Microphone tests."""

import sys
import time

import pytest

from wyoming.audio import AudioChunk
from wyoming.mic import MicProcessAsyncClient


async def test_mic_process_client_timestamp_milliseconds() -> None:
    """Chunk timestamps are in milliseconds, like the rest of the protocol."""
    async with MicProcessAsyncClient(
        rate=16000,
        width=2,
        channels=1,
        samples_per_chunk=2,
        program=sys.executable,
        program_args=["-c", "import sys; sys.stdout.buffer.write(bytes(4))"],
    ) as client:
        before_ms = time.monotonic_ns() // 1_000_000
        event = await client.read_event()
        after_ms = time.monotonic_ns() // 1_000_000

    assert event is not None
    chunk = AudioChunk.from_event(event)
    assert chunk.audio == bytes(4)
    assert chunk.timestamp is not None
    assert before_ms <= chunk.timestamp <= after_ms


@pytest.mark.parametrize("tail", [b"abcd", b"abcdx", b"x", b""])
async def test_mic_process_final_frames(tail: bytes) -> None:
    """A short final chunk contains whole interleaved frames only."""
    first = bytes(range(8))
    async with MicProcessAsyncClient(
        rate=16000,
        width=2,
        channels=2,
        samples_per_chunk=2,
        program=sys.executable,
        program_args=["-c", f"import sys; sys.stdout.buffer.write({first + tail!r})"],
    ) as client:
        event = await client.read_event()
        assert event is not None
        assert AudioChunk.from_event(event).audio == first

        if len(tail) >= 4:
            event = await client.read_event()
            assert event is not None
            assert AudioChunk.from_event(event).audio == tail[:4]

        assert await client.read_event() is None
