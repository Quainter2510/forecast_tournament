"""Unit tests for the pure scoring function."""
import pytest
from app.services.scoring import score_match_prediction


@pytest.mark.parametrize(
    "ph, pa, rh, ra, expected_pts, expected_exact",
    [
        # Exact score
        (2, 1, 2, 1, 5, True),
        (0, 0, 0, 0, 5, True),
        (3, 3, 3, 3, 5, True),
        # Same goal diff + correct winner
        (3, 1, 2, 0, 2, False),  # both home +2
        (0, 2, 0, 3, 2, False),  # both away +2→+3 — NO, diff differs (−2 vs −3)
        (1, 0, 2, 1, 2, False),  # home wins, diff +1 both
        (0, 1, 0, 2, 2, False),  # away wins, diff −1 both
        (2, 2, 1, 1, 2, False),  # draw, diff 0 both
        # Correct winner but different diff
        (2, 0, 1, 0, 1, False),  # home wins, different diff
        (0, 2, 0, 1, 1, False),  # away wins, different diff
        (3, 1, 1, 0, 1, False),  # home wins, different diff
        # Draw correct
        (1, 1, 2, 2, 2, False),  # draws, same diff (0)
        (0, 0, 1, 1, 2, False),  # draws, same diff (0)
        # Wrong winner
        (1, 0, 0, 1, 0, False),  # predicted home win, actual away win
        (2, 1, 1, 2, 0, False),
        (1, 1, 2, 0, 0, False),  # predicted draw, actual home win
        (0, 0, 1, 0, 0, False),  # predicted draw, actual home win
        # Edge cases
        (0, 20, 20, 0, 0, False),
        (5, 0, 0, 0, 1, False),  # predicted home win, actual draw
    ],
)
def test_score_match_prediction(ph, pa, rh, ra, expected_pts, expected_exact):
    pts, is_exact = score_match_prediction(ph, pa, rh, ra)
    assert pts == expected_pts, f"Expected {expected_pts} pts for ({ph}:{pa} vs real {rh}:{ra}), got {pts}"
    assert is_exact == expected_exact
