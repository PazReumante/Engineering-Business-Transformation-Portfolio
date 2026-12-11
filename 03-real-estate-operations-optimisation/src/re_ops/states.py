"""State machine for a property appraisal request (RE-01).

Rules are specified in ``docs/as-is-to-be.md`` (section 4). If the document
and this module disagree, the document wins and this module is the defect.

Design points
-------------
* Seven workflow states, strictly forward, one step at a time.
* Urgency and works status are separate dimensions. They never change the
  workflow state and the workflow state never changes them.
* Two transitions carry a guard: registering the order (needs an order date)
  and closing (needs the three closure checks).
* Invalid transitions raise ``InvalidTransition``; the record is unchanged.
* Everything here is a model. No real system, company or person is involved.
"""
from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass, field
from enum import Enum


class State(str, Enum):
    PENDING_QUERY = "pendiente_consulta"
    QUERY_SENT = "consulta_enviada"
    PENDING_ORDER = "pendiente_alta"
    PENDING_VISIT = "pendiente_cita"
    VISIT_SCHEDULED = "cita_agendada"
    REPORT_IN_PROGRESS = "informe_en_curso"
    CLOSED = "cierre"


class Urgency(str, Enum):
    NORMAL = "normal"
    URGENT = "urgente"


class WorkStatus(str, Enum):
    """Construction works on the asset. Independent of the workflow state."""

    NOT_APPLICABLE = "no_aplica"
    IN_PROGRESS = "obra_en_curso"
    FINISHED = "obra_terminada"


_ORDER = tuple(State)

# Single source of truth: each state allows only the next one; CLOSED is terminal.
ALLOWED_TRANSITIONS: dict[State, frozenset[State]] = {
    s: frozenset({_ORDER[i + 1]}) if i + 1 < len(_ORDER) else frozenset()
    for i, s in enumerate(_ORDER)
}


class InvalidTransition(ValueError):
    """Raised when a transition or guard is not satisfied."""


@dataclass(frozen=True)
class ClosureEvidence:
    """Closure rule: report received + value validated + systems updated."""

    report_received: bool = False
    value_validated: bool = False
    systems_updated: bool = False

    def missing(self) -> list[str]:
        return [k for k, v in vars(self).items() if not v]


@dataclass
class Appraisal:
    """A synthetic appraisal request. Dates are plain ``datetime.date``."""

    appraisal_id: str
    state: State = State.PENDING_QUERY
    urgency: Urgency = Urgency.NORMAL
    works: WorkStatus = WorkStatus.NOT_APPLICABLE
    order_date: _dt.date | None = None
    history: list[tuple[State, State]] = field(default_factory=list)

    def can_transition(self, target: State) -> bool:
        return target in ALLOWED_TRANSITIONS[self.state]

    def transition(
        self,
        target: State,
        *,
        order_date: _dt.date | None = None,
        closure: ClosureEvidence | None = None,
    ) -> State:
        target = State(target)
        if not self.can_transition(target):
            raise InvalidTransition(
                f"{self.state.value} -> {target.value} is not allowed"
            )
        # Guards are evaluated before any mutation so a failure leaves the
        # record untouched.
        if self.state is State.PENDING_ORDER:
            effective = order_date or self.order_date
            if effective is None:
                raise InvalidTransition("registering the order requires an order date")
        if target is State.CLOSED:
            if closure is None or closure.missing():
                missing = closure.missing() if closure else ["all closure checks"]
                raise InvalidTransition(f"cannot close; missing: {', '.join(missing)}")
        if self.state is State.PENDING_ORDER:
            self.order_date = order_date or self.order_date
        self.history.append((self.state, target))
        self.state = target
        return self.state

    def set_urgency(self, urgency: Urgency) -> None:
        if self.state is State.CLOSED:
            raise InvalidTransition("a closed appraisal cannot change urgency")
        self.urgency = Urgency(urgency)

    def set_works(self, works: WorkStatus) -> None:
        if self.state is State.CLOSED:
            raise InvalidTransition("a closed appraisal cannot change works status")
        self.works = WorkStatus(works)
