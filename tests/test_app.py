import unittest

import matplotlib

matplotlib.use("Agg")

from st_bragg.app import (  # noqa: E402
    DiffractionParameters,
    make_figure,
    preset_angles,
    reflect_line,
    wave_coordinates,
)


class DiffractionAppTest(unittest.TestCase):
    def test_reflect_line_returns_xy_coordinates(self):
        import numpy as np

        x = np.arange(-24.0, 24.1, 0.1)
        wave = reflect_line(x, np.zeros_like(x), 0.0, 0.2)

        self.assertEqual(wave.ndim, 2)
        self.assertEqual(wave.shape[1], 2)
        self.assertGreater(len(wave), 0)

    def test_wave_coordinates_support_initial_and_later_frames(self):
        parameters = DiffractionParameters(8.0, 5.0, 9.0)

        initial = wave_coordinates(parameters, 0.0)
        later = wave_coordinates(parameters, 40.0)

        self.assertEqual(initial[0].shape[1], 2)
        self.assertGreater(len(later[0]), 0)
        self.assertGreater(len(later[1]), 0)
        self.assertGreater(len(later[2]), 0)

    def test_preset_angles_reject_impossible_conditions(self):
        self.assertEqual(preset_angles(2.0, 12.0), (None, None))

    def test_figure_bounds_follow_lattice_spacing(self):
        parameters = DiffractionParameters(12.0, 5.0, 9.0)
        figure = make_figure(parameters, 40.0)
        axis = figure.axes[0]

        self.assertLessEqual(axis.get_xlim()[0], -36.0)
        self.assertGreaterEqual(axis.get_xlim()[1], 36.0)
        self.assertLessEqual(axis.get_ylim()[0], -27.0)
        figure.clear()


if __name__ == "__main__":
    unittest.main()
