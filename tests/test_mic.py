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


@pytest.mark.parametrize(
    "size,expected_chunks",
    [(0, []), (2, []), (4, [4]), (8, [8]), (12, [8, 4]), (14, [8, 4])],
)
async def test_mic_process_client_eof(size: int, expected_chunks: list[int]) -> None:
    """Keep complete stereo frames, even in a short last chunk."""
    audio = bytes(range(size))
    async with MicProcessAsyncClient(
        rate=16000,
        width=2,
        channels=2,
        samples_per_chunk=2,
        program=sys.executable,
        program_args=["-c", f"import sys; sys.stdout.buffer.write({audio!r})"],
    ) as client:
        # Each frame is four bytes and each full chunk is eight bytes.
        offset = 0
        for length in expected_chunks:
            event = await client.read_event()
            assert event is not None
            chunk = AudioChunk.from_event(event)
            assert chunk.audio == audio[offset : offset + length]
            assert chunk.timestamp is not None
            offset += length

        assert await client.read_event() is None
