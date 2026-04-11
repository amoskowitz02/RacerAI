"""Test that steering responsiveness is set for high-speed cornering."""
from config import P_ROT_ACC


def test_steering_responsiveness_bumped():
    """P_ROT_ACC should be 2.5 for better high-speed cornering with wide corners."""
    assert P_ROT_ACC == 2.5
