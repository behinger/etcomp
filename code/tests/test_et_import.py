import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from functions import et_import
from functions.et_helper import px2deg


class EyeLinkImportTest(unittest.TestCase):
    def test_vertical_velocity_uses_the_bottom_left_origin(self):
        missing = -32768
        raw_samples = pd.DataFrame(
            {
                "time": [1000, 1001, 1002, 1003, 1004],
                "errors": [0, 0, 0, 0, 0],
                "gx_left": [500, 510, missing, 550, missing],
                "gx_right": [missing, missing, 520, missing, 560],
                "gy_left": [500, 420, missing, 430, missing],
                "gy_right": [missing, missing, 440, missing, 450],
                "gxvel_left": [1, 7, missing, 2, missing],
                "gxvel_right": [missing, missing, -13, missing, -3],
                "gyvel_left": [1, 9, missing, missing, missing],
                "gyvel_right": [missing, missing, -11, missing, np.nan],
                "pa_left": [1, 1, missing, 1, missing],
                "pa_right": [missing, missing, 1, missing, 1],
            },
            dtype=float,
        )
        events = pd.DataFrame({"start": [1001], "end": [1003]})
        notes = pd.DataFrame(
            {
                "trialid_time": [1001],
                "trialid ": ["GRID element 1 pos-x 100 pos-y 200 grid-size 49 block 0"],
            }
        )

        with patch.object(et_import, "raw_el_data", return_value=(raw_samples, events, notes)):
            with patch.object(et_import, "fix_smallgrid_parser", side_effect=lambda msgs: msgs):
                samples, _, _ = et_import.import_el("fixture")

        np.testing.assert_allclose(samples["gy"], px2deg(np.array([660, 640, 650, 630]), "vertical"))
        np.testing.assert_array_equal(samples["gx_vel"], [7, -13, 2, -3])
        np.testing.assert_array_equal(samples["gy_vel"], [-9, 11, missing, np.nan])
