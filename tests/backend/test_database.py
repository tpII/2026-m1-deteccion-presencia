"""Comprobaciones del esquema SQLite y limpieza de tablas obsoletas."""

from app.database import get_db_connection, init_db
from app.repositories.telemetry_repository import telemetry_repo


async def test_init_db_creates_only_expected_tables_and_drops_empty_obsolete_tables():
    async with get_db_connection() as db:
        await db.execute("CREATE TABLE trials (id INTEGER PRIMARY KEY, case_id TEXT)")
        await db.execute("CREATE TABLE csi_captures (id INTEGER PRIMARY KEY, environment TEXT)")
        await db.execute("CREATE TABLE pir_usb_readings (id INTEGER PRIMARY KEY, motion INTEGER)")
        await db.commit()

    await init_db()
    await init_db()

    async with get_db_connection() as db:
        async with db.execute(
            "SELECT type, name FROM sqlite_master WHERE type IN ('table', 'view') ORDER BY type, name"
        ) as cursor:
            objects = [(row["type"], row["name"]) for row in await cursor.fetchall()]

    tables = {name for kind, name in objects if kind == "table"} - {"sqlite_sequence"}
    views = {name for kind, name in objects if kind == "view"}
    assert tables == {"csi_calibration_events", "observations", "telemetry"}
    assert views == {"evaluated_samples"}

    telemetry_repo.enqueue("pir", True, 1, 10)
    await telemetry_repo.flush()

    async with get_db_connection() as db:
        await db.execute("CREATE TABLE trials (id INTEGER PRIMARY KEY, case_id TEXT)")
        await db.execute("INSERT INTO trials (case_id) VALUES ('pir')")
        await db.commit()

    await init_db()
    async with get_db_connection() as db:
        async with db.execute("SELECT COUNT(*) FROM trials") as cursor:
            assert (await cursor.fetchone())[0] == 1
        async with db.execute("SELECT COUNT(*) FROM telemetry") as cursor:
            assert (await cursor.fetchone())[0] == 1


async def test_startup_adds_csi_columns_without_losing_old_telemetry():
    async with get_db_connection() as db:
        await db.execute("""
            CREATE TABLE telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT, case_id TEXT, timestamp TEXT, presence INTEGER,
                raw_value REAL, latency_ms REAL, score REAL
            )
        """)
        await db.execute("INSERT INTO telemetry VALUES (1, 'csi_router', '2026-01-01', 0, 25, 0, NULL)")
        await db.commit()

    await init_db()
    await init_db()
    [record] = await telemetry_repo.get_history("csi_router")
    assert record.raw_value == 25
    async with get_db_connection() as db:
        async with db.execute("SELECT amplitudes_json, source FROM telemetry WHERE id = 1") as cursor:
            row = await cursor.fetchone()
    assert tuple(row) == (None, None)
