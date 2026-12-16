import numpy as np

from atoms_challenge.saet_transfer import reference_points


def test_processed_reference_uses_xy_and_excludes_border():
    image = np.zeros((48, 56))
    image[12, 31] = 4
    image[36, 22] = 3
    image[1, 41] = 5
    np.testing.assert_array_equal(reference_points(image), [[31, 12], [22, 36]])


def test_scale_agreement_uses_physical_radius_and_one_to_one_matches():
    from atoms_challenge.saet_transfer import agreement_fraction

    primary = [[0, 0], [1, 0]]
    comparison = [[0.5, 0]]
    assert agreement_fraction(primary, comparison, .02) == 2 / 3
    assert agreement_fraction(primary, comparison, .10) == 0
    assert agreement_fraction([], [], .02) == 0
