import numpy as np
from scipy.ndimage import gaussian_filter

from atoms_challenge.overlap import matching_crop


def test_crop_survives_gain_offset_and_small_read_noise():
    rng = np.random.default_rng(42)
    original = gaussian_filter(rng.normal(size=(90, 94)), 0.9)
    crop = original[11:60, 17:73] * 2.2 + 0.6
    crop += rng.normal(0, 0.02, crop.shape)
    hit = matching_crop(crop, original)
    assert hit is not None
    assert (hit["offset_y"], hit["offset_x"]) == (11, 17)
    assert matching_crop(crop, rng.normal(size=original.shape)) is None


def test_periodic_lattice_ambiguity_is_not_reported_as_a_match():
    y, x = np.indices((96, 96))
    crystal = np.cos(x * np.pi / 4) + np.cos(y * np.pi / 4)
    assert matching_crop(crystal[8:56, 8:56], crystal) is None


def test_shifted_repeat_capture_with_same_shape():
    rng = np.random.default_rng(108)
    field = gaussian_filter(rng.normal(size=(90, 90)), 0.8)
    first = field[5:85, 5:85]
    repeat = 1.4 * field[8:88, 2:82] + rng.normal(0, 0.015, first.shape)
    assert matching_crop(first, repeat) is not None
