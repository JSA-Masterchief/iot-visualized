"""data/chips: the chip-level pin facts are complete, sourced and mapped to real board pins."""
import copy, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check, chipfacts  # noqa: E402


class ChipFacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.comps = check.load_all()
        cls.chips, cls.variants, cls.boards = chipfacts.load()

    def problems(self, chips=None, variants=None, boards=None):
        comps = copy.deepcopy(self.comps)
        chips = chips or self.chips
        variants = variants or self.variants
        boards = boards or self.boards
        chipfacts.attach(comps, chips, variants, boards)
        errs = []
        chipfacts.validate(comps, chips, variants, boards, errs)
        return errs

    def test_shipped_data_is_clean(self):
        self.assertEqual(self.problems(), [])
        self.assertGreaterEqual(len(self.boards), 60)

    def test_every_fact_has_a_reference_and_a_source(self):
        for cid, chip in self.chips.items():
            for f in chip["facts"]:
                self.assertTrue(f["ref"], f"{cid}/{f['id']}")
                self.assertTrue(f["src"], f"{cid}/{f['id']}")

    def test_unknown_gpio_is_caught(self):
        chips = copy.deepcopy(self.chips)
        chips["esp32"]["facts"][0]["gpios"] = ["99"]
        self.assertTrue(any("unknown GPIO '99'" in e for e in self.problems(chips=chips)))

    def test_missing_reference_or_source_is_caught(self):
        chips = copy.deepcopy(self.chips)
        chips["rp2040"]["facts"][0]["ref"] = ""
        chips["rp2040"]["facts"][1]["src"] = [7]
        errs = self.problems(chips=chips)
        self.assertTrue(any("missing 'ref'" in e for e in errs))
        self.assertTrue(any("src index 7" in e for e in errs))

    def test_board_that_is_not_a_board_is_caught(self):
        boards = dict(self.boards, lm35={"chip": "esp32", "direct": True})
        self.assertTrue(any("'lm35' is not a board" in e for e in self.problems(boards=boards)))

    def test_known_traps_land_on_the_right_pins(self):
        pins = {p["name"]: {t["kind"] for t in p.get("traps", [])} for p in self.comps["esp32-devkitc"]["pins"]}
        self.assertIn("strap", pins["IO12"])
        self.assertIn("input_only", pins["IO34"])
        self.assertIn("adc_wifi", pins["IO25"])
        self.assertNotIn("adc_wifi", pins["IO32"])        # GPIO32 is ADC1
        uno = {p["id"]: {t["kind"] for t in p.get("traps", [])} for p in self.comps["arduino-uno-r3"]["pins"]}
        self.assertIn("spi_ss", uno["D10"])
        pico = {p["id"]: p for p in self.comps["raspberry-pi-pico-2"]["pins"]}
        self.assertEqual(pico["GP26"]["chipio"], "26")


if __name__ == "__main__":
    unittest.main()
