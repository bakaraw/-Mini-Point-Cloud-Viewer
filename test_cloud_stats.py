import unittest

from cloud_stats import parse_points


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
