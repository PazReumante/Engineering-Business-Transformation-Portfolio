import datetime as dt
import itertools
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from re_ops import (  # noqa: E402
    ALLOWED_TRANSITIONS, Appraisal, ClosureEvidence, InvalidTransition,
    State, Urgency, WorkStatus,
)

OK = ClosureEvidence(True, True, True)
D = dt.date(2026, 1, 15)
ORDER = list(State)


def advance(a, to):
    while a.state is not to:
        nxt = ORDER[ORDER.index(a.state) + 1]
        a.transition(nxt, order_date=D, closure=OK)


class StateMachineTests(unittest.TestCase):
    def test_seven_states_in_documented_order(self):
        self.assertEqual(
            [s.value for s in State],
            ["pendiente_consulta", "consulta_enviada", "pendiente_alta",
             "pendiente_cita", "cita_agendada", "informe_en_curso", "cierre"],
        )

    def test_happy_path(self):
        a = Appraisal("SYN-001")
        advance(a, State.CLOSED)
        self.assertEqual(len(a.history), 6)
        self.assertEqual(a.order_date, D)

    def test_every_non_adjacent_pair_is_rejected(self):
        for src, dst in itertools.product(State, State):
            allowed = ORDER.index(dst) == ORDER.index(src) + 1
            a = Appraisal("SYN-002")
            advance(a, src)
            before = (a.state, list(a.history))
            if allowed:
                self.assertIn(dst, ALLOWED_TRANSITIONS[src])
                continue
            with self.assertRaises(InvalidTransition, msg=f"{src}->{dst}"):
                a.transition(dst, order_date=D, closure=OK)
            self.assertEqual((a.state, a.history), before)

    def test_closed_is_terminal(self):
        a = Appraisal("SYN-003")
        advance(a, State.CLOSED)
        self.assertEqual(ALLOWED_TRANSITIONS[State.CLOSED], frozenset())
        with self.assertRaises(InvalidTransition):
            a.transition(State.PENDING_QUERY)

    def test_order_requires_date(self):
        a = Appraisal("SYN-004")
        advance(a, State.PENDING_ORDER)
        with self.assertRaises(InvalidTransition):
            a.transition(State.PENDING_VISIT)
        self.assertIs(a.state, State.PENDING_ORDER)
        a.transition(State.PENDING_VISIT, order_date=D)
        self.assertEqual(a.order_date, D)

    def test_closure_requires_all_three_checks(self):
        for missing in ("report_received", "value_validated", "systems_updated"):
            a = Appraisal("SYN-005")
            advance(a, State.REPORT_IN_PROGRESS)
            ev = ClosureEvidence(**{**vars(OK), missing: False})
            with self.assertRaises(InvalidTransition) as cm:
                a.transition(State.CLOSED, closure=ev)
            self.assertIn(missing, str(cm.exception))
            self.assertIs(a.state, State.REPORT_IN_PROGRESS)
        a = Appraisal("SYN-005")
        advance(a, State.REPORT_IN_PROGRESS)
        with self.assertRaises(InvalidTransition):
            a.transition(State.CLOSED)

    def test_unknown_target_rejected(self):
        with self.assertRaises(ValueError):
            Appraisal("SYN-006").transition("inexistente")


class DimensionTests(unittest.TestCase):
    def test_urgency_and_works_do_not_move_state(self):
        a = Appraisal("SYN-010")
        a.set_urgency(Urgency.URGENT)
        a.set_works(WorkStatus.IN_PROGRESS)
        self.assertIs(a.state, State.PENDING_QUERY)
        self.assertEqual(a.history, [])

    def test_state_changes_do_not_touch_dimensions(self):
        a = Appraisal("SYN-011", urgency=Urgency.URGENT, works=WorkStatus.IN_PROGRESS)
        advance(a, State.CLOSED)
        self.assertIs(a.urgency, Urgency.URGENT)
        self.assertIs(a.works, WorkStatus.IN_PROGRESS)

    def test_dimensions_are_independent_of_each_other(self):
        for u, w in itertools.product(Urgency, WorkStatus):
            a = Appraisal("SYN-012", urgency=u, works=w)
            advance(a, State.REPORT_IN_PROGRESS)
            self.assertEqual((a.urgency, a.works), (u, w))

    def test_closed_record_is_frozen_for_dimensions(self):
        a = Appraisal("SYN-013")
        advance(a, State.CLOSED)
        with self.assertRaises(InvalidTransition):
            a.set_urgency(Urgency.URGENT)
        with self.assertRaises(InvalidTransition):
            a.set_works(WorkStatus.FINISHED)


if __name__ == "__main__":
    unittest.main()
