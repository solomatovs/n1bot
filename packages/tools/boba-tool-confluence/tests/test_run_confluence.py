"""Ручной прогон confluence-чтения: функции вызываются напрямую с явным cfg.

Профиль соединения берётся из [tool.confluence] конфига приложения.
"""

from __future__ import annotations

from typing import ClassVar

import pytest

from boba.config import bind
from boba.tool.confluence.tools import (
    ConfluenceHttp,
    ConfluenceToolsConfig,
    confluence_fetch,
    confluence_search,
    confluence_spaces,
)
from boba.toolkit.entry import ToolMain

pytestmark = [pytest.mark.run, pytest.mark.anyio]


class RunArgs:
    """Аргументы прогона: правятся перед запуском."""

    QUERY: ClassVar[str] = "данные"


@pytest.fixture(scope="module")
def confluence_cfg(raw_config) -> ConfluenceToolsConfig:
    return bind(raw_config, path="tool.confluence", model=ConfluenceToolsConfig)


async def test_run_confluence_spaces(confluence_cfg: ConfluenceToolsConfig) -> None:
    body = ToolMain.toolset(confluence_spaces)[0].coroutine
    if body is None:
        raise AssertionError("body is not None")

    content = (await body(limit=10, cfg=confluence_cfg)).llm_view()

    print(content)


async def test_run_confluence_search(confluence_cfg: ConfluenceToolsConfig) -> None:
    body = ToolMain.toolset(confluence_search)[0].coroutine
    if body is None:
        raise AssertionError("body is not None")

    content = (
        await body(query=RunArgs.QUERY, limit=5, offset=0, cfg=confluence_cfg)
    ).llm_view()

    print(content)


async def test_run_confluence_fetch(confluence_cfg: ConfluenceToolsConfig) -> None:
    body = ToolMain.toolset(confluence_fetch)[0].coroutine
    if body is None:
        raise AssertionError("body is not None")

    async with ConfluenceHttp(confluence_cfg) as http:
        pages = await http.search_json("type = page", limit=1, start=0, expand="space")
    assert pages["results"], "в настроенном Confluence нет доступных страниц"
    page_id = pages["results"][0]["id"]
    content = (await body(page_id=page_id, cfg=confluence_cfg)).llm_view()

    print(content[:500])
