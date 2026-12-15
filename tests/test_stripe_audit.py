import numpy as np
from scipy.ndimage import gaussian_filter

from atoms_challenge.stripe_audit import correct_line_offsets


def test_removes_row_offsets_without_transposing_the_image():
    rng = np.random.default_rng(64)
    clean = gaussian_filter(rng.normal(size=(88, 72)), 2)
    offsets = 0.4 * (-1.0) ** np.arange(clean.shape[0])
    striped = clean + offsets[:, None]
    corrected, axis = correct_line_offsets(striped)
    assert axis == "rows"
    assert corrected.shape == clean.shape
    assert np.mean((corrected - clean) ** 2) < 0.05 * np.mean((striped - clean) ** 2)


def test_constant_frame_is_left_alone():
    image = np.full((32, 32), 4.0)
    corrected, axis = correct_line_offsets(image)
    assert axis == "none"
    np.testing.assert_array_equal(corrected, image)
