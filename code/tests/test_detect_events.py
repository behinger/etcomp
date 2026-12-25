import sys
import types
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

# Vendor libraries that the event statistics do not use
stubs = {"pyedfread": types.SimpleNamespace(edf=None), "nslr_hmm": types.ModuleType("nslr_hmm")}
with patch.dict(sys.modules, stubs):
    from functions.detect_events import make_fixations
    from functions.detect_events_hmm import sampletype_to_event


def samples():
    # A fixation at (1, 2), followed by saccade samples at (11, 2)
    n_fix, n_sac = 20, 5
    return pd.DataFrame(
        {
            "smpl_time": np.arange(n_fix + n_sac) / 100.0,
            "gx": [1.0] * n_fix + [11.0] * n_sac,
            "gy": 2.0,
            "zero_pa": False,
            "neg_time": False,
        }
    )


class EventStatisticsTest(unittest.TestCase):
    def check(self, fixation):
        self.assertAlmostEqual(fixation["duration"], 0.2)
        self.assertAlmostEqual(fixation["mean_gx"], 1.0)
        self.assertAlmostEqual(fixation["rms"], 0.0, places=5)

    def test_fixation_excludes_sample_at_end_time(self):
        saccade = pd.DataFrame(
            {"start_time": [0.2], "end_time": [0.25], "type": ["saccade"]}
        )
        _, events = make_fixations(samples(), saccade, "pl")
        fixation = events[events["type"] == "fixation"].iloc[0]
        self.check(fixation)
        self.assertAlmostEqual(fixation["sd"], 0.0, places=5)

    def test_hmm_event_excludes_sample_at_end_time(self):
        etsamples = samples()
        etsamples["type"] = ["fixation"] * 20 + ["saccade"] * 5
        self.check(sampletype_to_event(etsamples, "fixation").iloc[0])
