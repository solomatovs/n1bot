"""HTTP-проба по адресу из того же конфига, с которым запускается Chainlit."""

import os
from contextlib import closing
from http import HTTPStatus
from http.client import HTTPConnection

from boba.chainlit.infra.config import ChainlitExtendConfig
from boba.chainlit.infra.entry import AppEntry
from boba.config import bind
from boba.runtime.config import AppLayers


def main() -> None:
    raw = AppLayers.compose(AppEntry.config_argument())
    config = bind(raw, AppEntry.SECTION, ChainlitExtendConfig)
    path = os.environ.get("BOBA_HEALTH_PATH", "/health")
    with closing(HTTPConnection("127.0.0.1", config.port, timeout=4)) as conn:
        conn.request("GET", f"{config.url_prefix.rstrip('/')}/{path.lstrip('/')}")
        response = conn.getresponse()
        if response.status != HTTPStatus.OK:
            raise SystemExit(f"HTTP {response.status} {response.reason}")


if __name__ == "__main__":
    main()
