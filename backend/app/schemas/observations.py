from typing import Literal

from pydantic import AwareDatetime, BaseModel

from app.schemas.telemetry import Environment

MeasuredCase = Literal["pir", "csi_router"]
ObservationScenario = Literal["absent", "present"]


class ObservationInput(BaseModel):
    case_id: MeasuredCase
    environment: Environment
    scenario: ObservationScenario | None
    observed_at: AwareDatetime


class Observation(BaseModel):
    id: int
    case_id: MeasuredCase
    environment: str
    scenario: ObservationScenario | None
    observed_at: str
    received_at: str


class EvaluatedSample(BaseModel):
    id: int
    timestamp: str
    detected_presence: bool
    observation_id: int
    scenario: ObservationScenario
    result: Literal["correct", "false_positive", "false_negative"]


class CalibrationCounts(BaseModel):
    id: int
    started_at: str
    finished_at: str | None = None
    outcome: str
    sample_count: int | None = None
    evaluated: int = 0
    false_positives: int = 0
    false_negatives: int = 0


class ObservationReport(BaseModel):
    marks: list[Observation]
    samples: list[EvaluatedSample]
    calibrations: list[CalibrationCounts]
