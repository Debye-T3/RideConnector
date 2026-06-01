from datetime import date

import pytest

from ride_connector.feedback import extract_issue_form_fields, parse_issue_form_body


ISSUE_BODY = """### weight_kg

71.4

### bedtime

01:20

### fatigue

7

### soreness

4

### research_pressure

8

### notes

上午有实验"""


def test_extract_issue_form_fields() -> None:
    fields = extract_issue_form_fields(ISSUE_BODY)

    assert fields["weight_kg"] == "71.4"
    assert fields["notes"] == "上午有实验"


def test_parse_issue_form_body_uses_external_feedback_date() -> None:
    feedback = parse_issue_form_body(ISSUE_BODY, feedback_date=date(2026, 5, 28))

    assert feedback.feedback_date == date(2026, 5, 28)
    assert feedback.weight_kg == 71.4
    assert feedback.checkin.fatigue == 7
    assert feedback.checkin.research_pressure == 8


def test_parse_issue_form_body_allows_only_weight() -> None:
    feedback = parse_issue_form_body(
        """### weight_kg

71.4
""",
        feedback_date=date(2026, 5, 28),
    )

    assert feedback.feedback_date == date(2026, 5, 28)
    assert feedback.weight_kg == 71.4
    assert feedback.checkin.has_any_value() is False


def test_parse_issue_form_body_allows_empty_optional_fields() -> None:
    feedback = parse_issue_form_body(
        """### weight_kg

_No response_

### fatigue

_No response_
""",
        feedback_date=date(2026, 5, 28),
    )

    assert feedback.weight_kg is None
    assert feedback.checkin.fatigue is None


def test_parse_issue_form_body_ignores_legacy_date_field() -> None:
    feedback = parse_issue_form_body(
        """### date

2026-05-01

### weight_kg

71.4
""",
        feedback_date=date(2026, 5, 28),
    )

    assert feedback.feedback_date == date(2026, 5, 28)
    assert feedback.weight_kg == 71.4


def test_parse_issue_form_body_rejects_bad_score() -> None:
    with pytest.raises(ValueError, match="between 1 and 10"):
        parse_issue_form_body(
            """### fatigue

11
""",
            feedback_date=date(2026, 5, 28),
        )
