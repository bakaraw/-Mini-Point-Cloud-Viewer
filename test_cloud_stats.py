import unittest

from cloud_stats import parse_points, sample_points, summarize_points


class ParsePointsTests(unittest.TestCase):
    def test_reads_three_numeric_coordinates_per_row(self):
        points, skipped = parse_points(b"1, 2.5, -3\r\n0,4,5\n")
        self.assertEqual(points, [(1.0, 2.5, -3.0), (0.0, 4.0, 5.0)])
        self.assertEqual(skipped, 0)

    def test_counts_each_invalid_row_once(self):
        points, skipped = parse_points(
            b"1,2,3\n\nbad,2,3\n1,2\n1,2,3,4\nNaN,2,3\n1,inf,3\n1,2,-inf\n"
        )
        self.assertEqual(points, [(1.0, 2.0, 3.0)])
        self.assertEqual(skipped, 7)

    def test_empty_file_has_no_rows_to_skip(self):
        self.assertEqual(parse_points(b""), ([], 0))


class SummarizePointsTests(unittest.TestCase):
    def test_bounds_and_centroid_use_valid_points_only(self):
        points, skipped = parse_points(b"1,2,3\nbad\n-1,4,5\n")
        self.assertEqual(
            summarize_points(points, skipped),
            {
                "valid_points": 2,
                "skipped_lines": 1,
                "bounding_box": {
                    "x": {"min": -1, "max": 1},
                    "y": {"min": 2, "max": 4},
                    "z": {"min": 3, "max": 5},
                },
                "centroid": {"x": 0, "y": 3, "z": 4},
            },
        )

    def test_all_invalid_rows_have_no_bounds_or_centroid(self):
        points, skipped = parse_points(b"bad\n1,2,inf\n")
        stats = summarize_points(points, skipped)
        self.assertEqual(stats, {
            "valid_points": 0,
            "skipped_lines": 2,
            "bounding_box": None,
            "centroid": None,
        })

class SamplePointsTests(unittest.TestCase):
    def test_sampling_keeps_both_ends(self):
        points = [(x, 0, 0) for x in range(9)]
        self.assertEqual(sample_points(points, 3), [points[0], points[4], points[8]])

    def test_sampling_keeps_all_points_at_or_below_limit(self):
        points = [(0, 0, 0), (1, 1, 1)]
        self.assertEqual(sample_points(points, 2), points)
        self.assertEqual(sample_points([], 2), [])
