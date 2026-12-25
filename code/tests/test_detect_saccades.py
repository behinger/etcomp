import unittest

import numpy as np
import pandas as pd

from functions.detect_saccades import apply_engbert_mergenthaler, interpolate_gaze


class GazeInterpolationTest(unittest.TestCase):
    def test_blink_gap_retains_legacy_pchip_intervals(self):
        times = np.linspace(0, 1, 5)
        samples = pd.DataFrame(
            {
                "smpl_time": times,
                "gx": [1, 2, np.nan, 4, 5],
                "gy": 10 + times,
                "type": ["sample", "sample", "blink", "sample", "sample"],
            }
        )

        gaze = interpolate_gaze(samples, fs=16)
        grid = np.linspace(0, 1, 17)
        expected_x = (
            [1, 1.15625, 1.5, 1.84375] + [np.nan] * 8 + [4, 4.15625, 4.5, 4.84375, 5]
        )

        np.testing.assert_array_equal(gaze["smpl_time"], grid)
        np.testing.assert_allclose(gaze["gx"], expected_x, equal_nan=True)
        np.testing.assert_allclose(gaze["gy"], 10 + grid)
        self.assertEqual(gaze["is_blink"].iloc[8], 1)


class SaccadePositionTest(unittest.TestCase):
    def test_raw_positions_follow_saccade_direction(self):
        x = np.r_[np.zeros(200), np.linspace(1, 10, 10), np.full(200, 10.0)]
        noise = np.random.default_rng(1).normal(0, 0.01, (len(x), 2))
        xy = np.c_[x, x / 2] + noise

        saccades = apply_engbert_mergenthaler(xy, np.zeros(len(x)), sample_rate=500)

        self.assertEqual(len(saccades), 1)
        saccade = saccades.iloc[0]
        start = int(saccade["raw_start_time"])
        end = int(saccade["raw_end_time"])
        np.testing.assert_array_equal(
            saccade[["raw_start_gx", "raw_start_gy"]].astype(float), xy[start]
        )
        np.testing.assert_array_equal(
            saccade[["raw_end_gx", "raw_end_gy"]].astype(float), xy[end]
        )
        self.assertLess(saccade["raw_start_gx"], saccade["raw_end_gx"])
