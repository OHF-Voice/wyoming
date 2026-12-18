"""Runs mDNS zeroconf service for Home Assistant discovery."""

import logging
import socket
import uuid
from typing import Optional

_LOGGER = logging.getLogger(__name__)

try:
    from zeroconf.asyncio import AsyncServiceInfo, AsyncZeroconf
except ImportError:
    _LOGGER.fatal("pip install zeroconf")
    raise

MDNS_TARGET_IP = "224.0.0.251"


class HomeAssistantZeroconf:
    """ZeroConf (mDNS) discovery for Home Assistant."""

    def __init__(
        self, port: int, name: Optional[str] = None, host: Optional[str] = None
    ) -> None:
        self.port = port
        self.name = name or _get_mac_address()

        # 0.0.0.0 listens on every interface, but is not an address to connect to
        if (not host) or (host == "0.0.0.0"):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as test_sock:
                    test_sock.setblocking(False)
                    test_sock.connect((MDNS_TARGET_IP, 1))
                    host = test_sock.getsockname()[0]
                _LOGGER.debug("Detected IP: %s", host)
            except OSError:
                if not host:
                    raise

                # No route to detect it: keep 0.0.0.0 rather than failing to start
                _LOGGER.warning("Could not detect an IP address to advertise")

        assert host
        self.host = host
        self._aiozc = AsyncZeroconf()

    async def register_server(self) -> None:
        """Register ZeroConf server."""

        service_info = AsyncServiceInfo(
            "_wyoming._tcp.local.",
            f"{self.name}._wyoming._tcp.local.",
            addresses=[socket.inet_aton(self.host)],
            port=self.port,
        )
        await self._aiozc.async_register_service(service_info)
        _LOGGER.debug("Zeroconf discovery enabled: %s", service_info)


def _get_mac_address() -> str:
    """Return MAC address formatted as hex with no colons."""
    return "".join(
        # pylint: disable=consider-using-f-string
        ["{:02x}".format((uuid.getnode() >> ele) & 0xFF) for ele in range(0, 8 * 6, 8)][
            ::-1
        ]
    )
