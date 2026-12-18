"""Zeroconf tests."""

import socket
from types import SimpleNamespace
from typing import Any, List, Optional, Tuple

import pytest

from wyoming.zeroconf import HomeAssistantZeroconf


class FakeAsyncZeroconf:
    """Records services instead of announcing them on the network."""

    def __init__(self) -> None:
        self.services: List[Any] = []

    async def async_register_service(self, info: Any) -> None:
        self.services.append(info)


def patch_ip_detection(monkeypatch: pytest.MonkeyPatch, ip: Optional[str]) -> None:
    """Make IP detection in wyoming.zeroconf return ip (None: no route)."""

    class FakeSocket:
        def __init__(self, *_args: Any) -> None:
            pass

        def __enter__(self) -> "FakeSocket":
            return self

        def __exit__(self, *_args: Any) -> None:
            pass

        def setblocking(self, _flag: bool) -> None:
            pass

        def connect(self, _address: Tuple[str, int]) -> None:
            if ip is None:
                raise OSError("Network is unreachable")

        def getsockname(self) -> Tuple[str, int]:
            return (ip or "", 12345)

    monkeypatch.setattr(
        "wyoming.zeroconf.socket",
        SimpleNamespace(
            socket=FakeSocket,
            AF_INET=socket.AF_INET,
            SOCK_DGRAM=socket.SOCK_DGRAM,
            inet_aton=socket.inet_aton,
        ),
    )


async def test_register_server_listening_on_all_interfaces(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A server listening on 0.0.0.0 advertises the detected address instead."""
    fake_zeroconf = FakeAsyncZeroconf()
    monkeypatch.setattr("wyoming.zeroconf.AsyncZeroconf", lambda: fake_zeroconf)
    patch_ip_detection(monkeypatch, "192.0.2.10")

    await HomeAssistantZeroconf(
        port=10300, name="test", host="0.0.0.0"
    ).register_server()

    # 0.0.0.0 is not an address other machines can connect to
    assert fake_zeroconf.services[0].parsed_addresses() == ["192.0.2.10"]


def test_listening_on_all_interfaces_without_route(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Without a route to detect the address, 0.0.0.0 is kept and nothing fails."""
    monkeypatch.setattr("wyoming.zeroconf.AsyncZeroconf", FakeAsyncZeroconf)
    patch_ip_detection(monkeypatch, None)

    assert HomeAssistantZeroconf(port=10300, name="test", host="0.0.0.0").host == (
        "0.0.0.0"
    )
