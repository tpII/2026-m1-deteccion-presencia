"""Tests de serialización y validación de esquemas Pydantic."""

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.constants import CaseId
from app.schemas.observations import ObservationInput
from app.schemas.telemetry import CsiRawSample, TelemetrySample


@pytest.mark.parametrize("amplitudes", [[], [float("nan")], [float("inf")]])
def test_csi_rejects_empty_or_non_finite_amplitudes(amplitudes):
    with pytest.raises(ValidationError):
        CsiRawSample(case_id="csi_router", amplitudes=amplitudes)


def test_telemetry_sample_schema():
    sample = TelemetrySample(
        case_id=CaseId.PIR,
        source="esp32_test",
        presence=True,
        raw_value=1.0,
        latency_ms=145.0,
    )
    assert sample.case_id == CaseId.PIR
    assert sample.presence is True
    dumped = sample.model_dump()
    assert dumped["case_id"] == "pir"
    assert "timestamp" in dumped


def test_csi_raw_sample_schema():
    sample = CsiRawSample(
        case_id=CaseId.CSI_ROUTER,
        amplitudes=[20.5, 21.0, 19.8],
        latency_ms=315.0,
    )
    assert len(sample.amplitudes) == 3
    assert sample.case_id == CaseId.CSI_ROUTER


@pytest.mark.parametrize("case_id", ["pir", "csi_router"])
@pytest.mark.parametrize("scenario", ["present", "absent", None])
def test_observation_accepts_only_presence_absence_or_none(case_id, scenario):
    item = ObservationInput(
        case_id=case_id,
        environment="Casa A",
        scenario=scenario,
        observed_at=datetime(2026, 11, 21, 15, tzinfo=timezone.utc),
    )
    assert item.scenario == scenario


@pytest.mark.parametrize("case_id", ["pir", "csi_router"])
@pytest.mark.parametrize("scenario", ["left_of_pir", "right_of_pir", "near_router"])
def test_observation_rejects_removed_scenarios(case_id, scenario):
    with pytest.raises(ValidationError):
        ObservationInput(
            case_id=case_id,
            environment="Casa A",
            scenario=scenario,
            observed_at=datetime(2026, 11, 21, 15, tzinfo=timezone.utc),
        )
