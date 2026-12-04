import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from geometry import MODELS
from transforms3d import rotation_y, transform_vertices
from camera import camera_coordinates
from projection import project

class MathTests(unittest.TestCase):
    # Проверяем геометрию, поворот, систему камеры и свойства обеих проекций.
    def test_geometry(self):
        self.assertEqual((len(MODELS["Cube"]["vertices"]), len(MODELS["Cube"]["edges"])), (8,12))
        self.assertEqual((len(MODELS["Pyramid"]["vertices"]), len(MODELS["Pyramid"]["edges"])), (5,8))
        for model in MODELS.values():
            self.assertLessEqual(np.linalg.norm(model["vertices"], axis=1).max(), 2)

    def test_rotation_360(self):
        v = MODELS["Cube"]["vertices"]
        np.testing.assert_allclose(transform_vertices(v, rotation_y(360)), v, atol=1e-12)

    def test_camera_depth_and_axes(self):
        result = camera_coordinates([[0,0,0],[1,0,0],[0,1,0]], 0, 0, 7)
        np.testing.assert_allclose(result, [[0,0,7],[1,0,7],[0,1,7]])

    def test_projection_distance(self):
        p = np.array([[1., 1., 5.], [1., 1., 10.]])
        ortho = project(p, (0,0), "Orthographic")
        persp = project(p, (0,0), "Perspective")
        np.testing.assert_allclose(ortho[0], ortho[1])
        np.testing.assert_allclose(persp[0], 2 * persp[1])
        self.assertLess(persp[0,1], 0)

    def test_invalid_depth(self):
        result = project([[1, 1, 0], [1, 1, -2], [1, 1, 1]], (0,0), "Perspective")
        self.assertTrue(np.isnan(result[:2]).all())
        self.assertTrue(np.isfinite(result[2]).all())

    def test_invalid_camera(self):
        with self.assertRaises(ValueError): camera_coordinates([[0,0,0]], 0, 0, 0)

    def test_camera_range_keeps_models_visible(self):
        for yaw in range(0, 360, 30):
            for pitch in (-80, 0, 80):
                for model in MODELS.values():
                    depth = camera_coordinates(model["vertices"], yaw, pitch, 4.5)[:,2]
                    self.assertTrue((depth > 0.1).all())

if __name__ == "__main__": unittest.main()
