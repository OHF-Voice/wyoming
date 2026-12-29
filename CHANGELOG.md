# Changelog

## Unreleased

- `AsyncStdioServer` calls the handler's `disconnect` when it stops, like the TCP and Unix servers
    - Previously `disconnect` never ran over stdio, so cleanup there was skipped
    - Runs on end of input, when `handle_event` returns false, on SIGTERM, and when `handle_event` raises
- `read_event` and `async_read_event` return `None` when the header is not a JSON object with a string event type

## 1.12.0

- Add optional `acknowledge` to `handled`
    - True tells the client a short sound is enough instead of speaking `text`
    - `text` is still the response, for clients that show it
- `AudioChunkConverter` averages channels when converting to mono
    - Stereo was summed, doubling the level and clipping loud samples
    - More than two channels were read as stereo pairs, stretching the audio
- `AudioChunkConverter` treats 8-bit audio as unsigned when mixing channels and resampling
    - Samples were read as signed, so mixing and resampling near silence (128) wrapped around into loud spikes
    - Applies when the output stays 8-bit and when converting to or from 8-bit
- `pyaudioop.ratecv` rounds like `audioop.ratecv` (Python 3.13+)
- `wav_to_chunks` sends the `timestamp` argument on `audio-start`, and chunk timestamps no longer drift from rounding
- `async_read_event` returns `None` when the stream closes mid-event, like `read_event`
- `read_event` and `async_read_event` return `None` when `data_length` or `payload_length` is not an integer
    - Previously a `TypeError` escaped and ended the connection's handler task
- `AsyncEventHandler` treats a lost connection during writes as a disconnect instead of an unhandled task exception
- `WakeProcessAsyncClient` returns `None` when the wake program exits
    - Previously every read after exit returned a detection with no name at once
- `MicProcessAsyncClient` stamps audio chunks in milliseconds, like the rest of the protocol
    - Previously the timestamp was in nanoseconds

## 1.11.0

- Require Python 3.10 or later (drop 3.8 and 3.9)
- `voice` in `synthesize` and `synthesize-start` now carries `name`, `language`, and `speaker` together
    - Previously `language` was dropped whenever `name` was set
    - `language` is the language of the text, and selects a voice if `name` is not set
- Add optional `continue_conversation` to `handled`
    - True tells the client to listen for a response without a wake word
    - Carried on `handled` only, which streaming services must send anyway
- `transcript-chunk` now carries the transcript so far instead of a fragment to append
    - Each chunk replaces the previous one, so an ASR system can revise words it has already reported
    - Services advertising `supports_transcript_streaming` must send whole transcripts from this version on
- Add `--language` and the `language` query parameter to the HTTP TTS server (sent along with the voice name, if set)
- HTTP ASR server returns a `chunks` list when the Wyoming service streams the transcript

## 1.10.2

- HTTP servers now require `--uri` or `--allow-uri-override`
    - The `uri` query parameter is rejected unless `--allow-uri-override` is set
    - Request URIs are restricted to `tcp://` and `unix://`
- HTTP servers no longer return exception details to the client
- Add `--connect-timeout` (default 10s) and `--read-timeout` (default 300s) to HTTP servers
- Add optional `connect_timeout` and `read_timeout` to `AsyncClient` (disabled by default)
- Fix default language for HTTP ASR server using `--model` instead of `--language`
- Add `SECURITY.md` describing the security model and how to report an issue

## 1.10.1

- Gracefully stop servers on SIGTERM so apps exit cleanly with code 0
- Fix 8-bit audio conversion and add bias

## 1.10.0

- Add VAD and audio preferences to ASR program
- Add `select-program` to choose a program by name for the lifetime of a connection (defaults to the first program of each type)
- Add `vad_sensitivity`, `transcript_names`, and `transcript_terms` to `transcribe`
- Add `text_format` so `synthesize` and `synthesize-start` (e.g., for "ssml")

## 1.9.0

- Add `intents-start` and `intents-end` to allow for multiple intents to be recognized
- Add `supports_home_control` flag to indicate an intent handling program may execute home control actions
- Add `user-event` for user-defined events
- Add `wake_words` query parameter to wake server

## 1.8.0

- Fix ZeroConf

## 1.7.2

- Fix event data being `None`

## 1.7.1

- Loosen Python version requirement

## 1.7.0

- Add streaming to `tts`, `handle`, and `asr`
- Add `context` to more events
- Add more tests

## 1.6.2

- Fix http requirements
- Add missing http conf files

## 1.6.1

- Migrate to pyproject.toml
- Add `language` to `transcript`

## 1.6.0

- Update `run-pipeline` to be bi-directional
    - Add `wake_word_name`
    - Add `wake_word_names`
    - Add `announce_text`
    - Remove `snd_format`
- Update satellite info
    - Add `has_vad`
    - Add `active_wake_words`
    - Add `max_active_wake_words`
    - Add `supports_trigger`
    - Remove `snd_format`
- Add `mic` and `snd` to `info` message
- Update wake word satellite
    - Support remote pipeline triggering
    - Support local VAD

## 1.5.4

- Add support for voice timers
    - `timer-started`
    - `timer-updated`
    - `timer-cancelled`
    - `timer-finished`
- Add `speaker` field to `detect` event
- Refactor HTTP servers

## 1.5.3

- Add `phrase` to wake word model info
- Add tests to CI

## 1.5.2

- Fix missing VERSION file

## 1.5.1

- Add `version` to info artifacts
- Use Python package version in Wyoming JSON header
- Add `pause-satellite` message

## 1.5.0

- Add `ping` and `pong` messages
- Add `satellite-connected` and `satellite-disconnected` messages

## 1.4.2

- Add `streaming-started` and `streaming-stopped`

## 1.3.0

- Add `intent` and `satellite` to info message
- Add optional `text` response to `Intent` message
- Add `context` to intent/handle events
- Use internal `audioop` replacement
- Add zeroconf discovery
