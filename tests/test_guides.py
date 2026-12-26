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


def test_analytics_snippet_is_off_by_default_and_respects_dnt():
    import build_site as B
    old = dict(B.ANALYTICS), B.ANALYTICS_FILE
    try:
        B.ANALYTICS_FILE = Path("does-not-exist.json")
        B.ANALYTICS.update({"provider": "", "code": ""})
        assert B.analytics_snippet() == ""
        assert "goatcounter" not in B.head("t", "d", 0)
        B.ANALYTICS.update({"provider": "goatcounter", "code": "my-site"})
        s = B.analytics_snippet()
        assert 'https://my-site.goatcounter.com/count' in s and "gc.zgo.at/count.js" in s and "doNotTrack" in s and "globalPrivacyControl" in s
        B.ANALYTICS.update({"code": "bad code<"})
        try:
            B.analytics_snippet(); raise AssertionError("accepted a bad code")
        except SystemExit:
            pass
    finally:
        B.ANALYTICS.clear(); B.ANALYTICS.update(old[0]); B.ANALYTICS_FILE = old[1]
