"""The visualizer records the same run the interpreter performs."""

import unittest

from marie import visualizer


class VisualizerTest(unittest.TestCase):
    def test_records_steps_output_and_writes(self):
        data = visualizer.record("Input\nStore X\nOutput\nHalt\nX, Dec 0\n", [5])
        self.assertEqual(len(data["frames"]), 4)
        self.assertEqual(data["output"], [5])
        self.assertEqual(data["frames"][1]["write"], [4, 5])

    def test_records_the_error(self):
        data = visualizer.record("Loop, Jump Loop\n", [])
        self.assertTrue(data["cut"])
        self.assertEqual(visualizer.record("Lod\n", [])["error"]["line"], 1)

    def test_source_cannot_break_out_of_the_script(self):
        page = visualizer.render(visualizer.record("Halt / </script>\n", []), "a.mas")
        self.assertEqual(page.count("</script>"), 1)


if __name__ == "__main__":
    unittest.main()
