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


def test_row_offset_fraction_distinguishes_stripes_from_cross_row_texture():
    import numpy as np

    from atoms_challenge.saet_transfer import row_offset_fraction

    rows, columns = np.indices((32, 32))
    texture = (-1.) ** (rows + columns)
    striped = texture + 3 * (-1.) ** rows
    assert row_offset_fraction(texture) == 0
    assert row_offset_fraction(striped) > .5
    assert row_offset_fraction(2 * striped + 100) == row_offset_fraction(striped)
    assert row_offset_fraction(np.ones((8, 8))) == 0
