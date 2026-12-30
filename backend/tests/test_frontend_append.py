from pathlib import Path

SCREENS = Path(__file__).resolve().parents[1] / "static" / "screens"


def test_screens_spread_their_cards():  # bug in v1.0: el.append(array) printed "[object HTMLDivElement]"
    assert "...rows, err," in (SCREENS / "review.js").read_text()  # SREE-5
    assert "...d.risks.map(" in (SCREENS / "dashboard.js").read_text()  # SREE-7
    assert "...d.actions.map(" in (SCREENS / "actions.js").read_text()  # SREE-9
