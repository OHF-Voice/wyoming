"""Wake tests."""

import sys
from pathlib import Path

from wyoming.audio import AudioChunk, AudioStart
from wyoming.wake import Detection, WakeProcessAsyncClient


async def test_wake_process_client_stops_when_program_exits() -> None:
    """A program that exits ends the stream instead of repeating detections."""
    async with WakeProcessAsyncClient(
        rate=16000,
        width=2,
        channels=1,
        program=sys.executable,
        program_args=["-c", "print('okay_nabu'); print()"],
    ) as client:
        event = await client.read_event()
        assert event is not None
        assert Detection.from_event(event).name == "okay_nabu"

        # Blank line is a detection without a name
        event = await client.read_event()
        assert event is not None
        assert Detection.from_event(event).name is None

        # Program exited
        assert await client.read_event() is None


async def test_wake_process_client_resampling_restarts_for_each_stream(
    tmp_path: Path,
) -> None:
    """Interpolate between chunks but not between separate streams."""
    output = tmp_path / "output.raw"
    async with WakeProcessAsyncClient(
        rate=16000,
        width=2,
        channels=1,
        program=sys.executable,
        program_args=[
            "-c",
            "import sys; from pathlib import Path; "
            "Path(sys.argv[1]).write_bytes(sys.stdin.buffer.read())",
            str(output),
        ],
    ) as client:
        for sample in (1000, 0):
            await client.write_event(AudioStart(8000, 2, 1).event())
            for _ in range(2):
                audio = sample.to_bytes(2, "little", signed=True)
                await client.write_event(AudioChunk(8000, 2, 1, audio).event())

    # Two samples at 8 kHz produce three at 16 kHz for each stream.
    assert output.read_bytes() == (1000).to_bytes(2, "little") * 3 + bytes(6)
