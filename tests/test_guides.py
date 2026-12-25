import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check, guides


def test_contributor_field_validation():
    assert check.contributor_problems({}) == []
    assert check.contributor_problems({"contributor": "alice-1"}) == []
    assert check.contributor_problems({"contributor": ["a", "b"]}) == []
    assert check.contributor_problems({"contributor": "a@b.com"})
    assert check.contributor_problems({"contributor": "@alice"})
    assert check.contributor_problems({"contributor": []})


def test_credit_line_only_when_field_present():
    assert guides.credit_html({}) == ""
    assert "github.com/alice-1" in guides.credit_html({"contributor": "alice-1"})
