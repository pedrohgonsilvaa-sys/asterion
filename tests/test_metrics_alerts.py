"""B6: operation metrics (/metrics) and operator alerts. Not game rules."""

from __future__ import annotations

import pytest

from asterion.bot.ops_alerts import (
    AlertThresholds,
    OpsAlerter,
    check_and_alert,
    job_problems,
    outbox_problems,
)
from asterion.infrastructure.metrics import (
    Counter,
    Gauge,
    Histogram,
    JobHealth,
    Registry,
    authorized,
)


def test_registry_renders_prometheus_text() -> None:
    registry = Registry()
    hits = registry.register(Counter("x_total", "Hits.", ("kind",)))
    level = registry.register(Gauge("x_level", "Level."))
    took = registry.register(Histogram("x_seconds", "Time.", ("kind",), buckets=(0.1, 1.0)))
    hits.inc(kind='a"b')
    hits.inc(2, kind='a"b')
    level.set(1.5)
    took.observe(0.05, kind="a")
    took.observe(0.5, kind="a")
    text = registry.render()
    assert "# TYPE x_total counter" in text
    assert 'x_total{kind="a\\"b"} 3' in text
    assert "x_level 1.5" in text
    assert 'x_seconds_bucket{kind="a",le="0.1"} 1' in text
    assert 'x_seconds_bucket{kind="a",le="1"} 2' in text
    assert 'x_seconds_bucket{kind="a",le="+Inf"} 2' in text
    assert 'x_seconds_count{kind="a"} 2' in text
    assert 'x_seconds_sum{kind="a"} 0.55' in text
    with pytest.raises(ValueError):
        hits.inc(kind="a", extra="b")
    with pytest.raises(ValueError):
        hits.inc(-1, kind="a")






def test_authorized() -> None:
    assert authorized(None, None)
    assert authorized("Bearer s3", "s3")
    assert not authorized(None, "s3")
    assert not authorized("Bearer nope", "s3")






class _Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


async def test_alerter_sends_once_repeats_after_cooldown_and_resolves() -> None:
    sent: list[str] = []

    async def send(text: str) -> None:
        sent.append(text)

    clock = _Clock()
    alerter = OpsAlerter(send, AlertThresholds(cooldown_seconds=600), clock)
    problem = {"banco de dados": "o banco de dados não responde."}
    await alerter.publish(problem)
    clock.now = 300
    await alerter.publish(problem)
    assert len(sent) == 1 and sent[0].startswith("⚠️")
    clock.now = 601
    await alerter.publish(problem)
    assert len(sent) == 2
    await alerter.publish({})
    assert sent[-1] == "✅ Asterion: resolvido — banco de dados"
    await alerter.publish({})
    assert len(sent) == 3


async def test_alerter_retries_when_telegram_fails() -> None:
    attempts: list[str] = []

    async def send(text: str) -> None:
        attempts.append(text)
        if len(attempts) == 1:
            raise RuntimeError("telegram down")

    alerter = OpsAlerter(send, AlertThresholds(), _Clock())
    problem = {"k": "algo"}
    assert await alerter.publish(problem) == []
    assert await alerter.publish(problem) == ["algo"]


async def test_dead_notice_only_when_dead_grows() -> None:
    sent: list[str] = []

    async def send(text: str) -> None:
        sent.append(text)

    clock = _Clock()
    alerter = OpsAlerter(send, AlertThresholds(cooldown_seconds=600), clock)
    assert await alerter.dead_notice(4) is None  # first check is the baseline
    assert await alerter.dead_notice(4) is None
    assert "2 aviso(s)" in (await alerter.dead_notice(6) or "")
    clock.now = 100
    assert await alerter.dead_notice(7) is None  # cooldown
    clock.now = 700
    assert await alerter.dead_notice(8) is not None
    assert len(sent) == 2


def test_job_and_outbox_problems() -> None:
    health = {"a": JobHealth(3, "RuntimeError: x"), "b": JobHealth(2, "y")}
    problems = job_problems(health, 3)
    assert list(problems) == ["job a"]
    assert "3 vezes seguidas" in problems["job a"]
    thresholds = AlertThresholds(outbox_backlog=10, outbox_age_seconds=600)
    assert outbox_problems({"pending": 5, "processing": 4}, 599.0, thresholds) == {}
    found = outbox_problems({"pending": 6, "processing": 4}, 600.0, thresholds)
    assert set(found) == {"fila da Outbox", "atraso da Outbox"}
    assert outbox_problems({}, None, thresholds) == {}


async def test_check_and_alert_reports_database_down(monkeypatch) -> None:
    from asterion.bot import ops_alerts

    async def down(engine, timeout=5.0):
        return False

    monkeypatch.setattr(ops_alerts, "database_up", down)
    sent: list[str] = []

    async def send(text: str) -> None:
        sent.append(text)

    texts = await check_and_alert(OpsAlerter(send), None, None)
    assert texts == ["o banco de dados não responde."]




def test_scheduler_adds_unlocked_alert_job_and_instruments_jobs(monkeypatch) -> None:
    from asterion.bot import round_scheduler
    from asterion.config import get_settings

    settings = get_settings()
    monkeypatch.setattr(settings, "alert_chat_id", -100123)
    monkeypatch.setattr(settings, "telegram_bot_enabled", True)
    wrapped: list[str] = []
    real = round_scheduler.instrument_job

    def spy(job_id, job):
        wrapped.append(job_id)
        return real(job_id, job)

    monkeypatch.setattr(round_scheduler, "instrument_job", spy)
    locked: list[str] = []
    monkeypatch.setattr(
        round_scheduler, "_exclusive", lambda engine, job_id, job: locked.append(job_id) or job
    )
    scheduler = round_scheduler.build_round_scheduler()
    ids = {job.id for job in scheduler.get_jobs()}
    assert round_scheduler.OPS_ALERTS_JOB in ids
    assert set(wrapped) == ids
    assert round_scheduler.OPS_ALERTS_JOB not in locked
    assert "outbox-dispatch" not in locked
    assert "hunt-round-advance" in locked


def test_blank_optional_ids_from_env_example_mean_unset(monkeypatch) -> None:
    from asterion.config import Settings

    for name in ("METRICS_PORT", "ALERT_CHAT_ID", "COMMUNITY_CHAT_ID", "PATRON_PRICE_CENTS"):
        monkeypatch.setenv(f"ASTERION_{name}", "")
    settings = Settings(_env_file=None)
    assert settings.metrics_port is None
    assert settings.alert_chat_id is None
    assert settings.community_chat_id is None
    assert settings.patron_price_cents is None
