"""Плагин pytest общего стенда: конфиг приложения, тестовая база и пул, kerberos.

Конфиг берётся как приложением: BOBA_CONFIG_PATH либо conf/config.toml в BOBA_BASE.
"""

import os
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from omegaconf import DictConfig

from boba.config import bind
from boba.db.postgres import AsyncPostgresPool
from boba.db.postgres.connection import PostgresConfig
from boba.runtime.config import ConfigLocator, RawConfig, RuntimeConfig
from boba.sandbox import CgroupError, CgroupManager, GroupLimits
from boba.stand.database import TestDatabase
from boba.stand.site import StandLayers
from boba.stand_core.context import call_context_cleared

__all__ = ["call_context_cleared"]


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(scope="session")
def delegated_cgroup() -> None:
    """Проверяет миграцию дочернего процесса в делегированное поддерево стенда."""
    base = os.environ.get("BOBA_CGROUP_BASE", "/sys/fs/cgroup/boba")
    if not (Path(base) / "cgroup.procs").is_file():
        pytest.skip(f"нет делегированной cgroup {base}")

    manager = CgroupManager(base)
    try:
        leaf = manager.acquire(GroupLimits())
        try:
            manager.probe_migration(leaf)
        finally:
            manager.release(leaf)
    except CgroupError as exc:
        pytest.skip(f"миграция в cgroup {base} недоступна: {exc}")


@pytest.fixture(scope="session")
def raw_config() -> DictConfig:
    """Конфиг приложения со стендовым слоем conf/stand.toml поверх."""
    RawConfig.load(ConfigLocator.path())

    path = ConfigLocator.path()
    raw = StandLayers.compose(path)
    if not isinstance(raw, DictConfig):
        got = type(raw).__name__
        msg = f"stand config {path}: expected to compose into a table, got {got}"
        raise TypeError(msg)

    return raw


@pytest.fixture(scope="session")
def runtime_config(raw_config: DictConfig) -> RuntimeConfig:
    """Конфиг рантайма без побочных действий загрузчика: кэши kerberos ставит стенд."""
    return bind(raw_config, path=RuntimeConfig.SECTION, model=RuntimeConfig)


@pytest.fixture(scope="session", autouse=True)
def kerberos_workspace(
    runtime_config: RuntimeConfig, tmp_path_factory: pytest.TempPathFactory
) -> None:
    """Кэши билетов теста: тела инструментов ждут настроенный workspace."""
    from boba.krb import KerberosWorkspace  # noqa: PLC0415

    cache = tmp_path_factory.mktemp("krb-cache")
    KerberosWorkspace.configure(runtime_config.krb.config, str(cache))


@pytest.fixture(scope="session")
async def test_database(runtime_config: RuntimeConfig) -> str:
    return await TestDatabase.ensure(runtime_config.data_layer.postgres)


@pytest.fixture
def test_postgres(runtime_config: RuntimeConfig, test_database: str) -> PostgresConfig:
    """Профиль тестовой базы: тем, кто подключается сам, а не пулом."""
    return TestDatabase.config_of(runtime_config.data_layer.postgres, test_database)


@pytest.fixture
async def pool(
    runtime_config: RuntimeConfig, test_database: str
) -> AsyncIterator[AsyncPostgresPool]:
    """Пул в тестовой базе с search_path на схему хранения приложения."""
    postgres = TestDatabase.config_of(runtime_config.data_layer.postgres, test_database)
    p = AsyncPostgresPool(postgres.with_schema(runtime_config.data_layer.db_schema))
    await p.open()
    try:
        yield p
    finally:
        await p.close()
