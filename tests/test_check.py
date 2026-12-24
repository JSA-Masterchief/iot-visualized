"""The checker must catch real wiring mistakes, not just pass good ones.

    python -m unittest discover tests
"""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check  # noqa: E402

C = check.load_all()


def wire(module, mpin, board, bpin):
    m, b = C[module], C[board]
    mp = next(p for p in m["pins"] if p["id"] == mpin)
    bp = next(p for p in b["pins"] if p["id"] == bpin)
    return check.check_wire(m, mp, b, bp)


class GoodWiring(unittest.TestCase):
    def test_examples_on_uno_pass(self):
        self.assertEqual(wire("hc-sr04", "ECHO", "arduino-uno-r3", "D10"), [])
        self.assertEqual(wire("hc-sr04", "VCC", "arduino-uno-r3", "5V"), [])
        self.assertEqual(wire("dht22", "DATA", "arduino-uno-r3", "D2"), [])

    def test_dht22_works_on_esp32_3v3(self):
        self.assertEqual(wire("dht22", "VDD", "esp32-devkitc", "J2_1"), [])     # 3V3
        self.assertEqual(wire("dht22", "DATA", "esp32-devkitc", "J3_13"), [])   # IO4


class BadWiring(unittest.TestCase):
    def test_5v_echo_into_esp32_is_caught(self):
        errs = wire("hc-sr04", "ECHO", "esp32-devkitc", "J3_13")
        self.assertTrue(any("above" in e for e in errs), errs)

    def test_hcsr04_on_3v3_is_caught(self):
        errs = wire("hc-sr04", "VCC", "esp32-devkitc", "J2_1")
        self.assertTrue(any("accepts" in e for e in errs), errs)

    def test_driving_an_input_only_pin_is_caught(self):
        errs = wire("hc-sr04", "TRIG", "esp32-devkitc", "J2_5")                 # IO34
        self.assertTrue(any("input-only" in e for e in errs), errs)

    def test_flash_pin_is_caught(self):
        errs = wire("dht22", "DATA", "esp32-devkitc", "J2_16")                  # SD2
        self.assertTrue(any("flash" in e for e in errs), errs)

    def test_serial_pins_are_caught(self):
        errs = wire("dht22", "DATA", "arduino-uno-r3", "D0")
        self.assertTrue(any("USB serial" in e for e in errs), errs)

    def test_power_to_signal_is_caught(self):
        errs = wire("dht22", "VDD", "arduino-uno-r3", "D5")
        self.assertTrue(any("not a power pin" in e for e in errs), errs)

    def test_ground_mixup_is_caught(self):
        errs = wire("dht22", "GND", "arduino-uno-r3", "5V")
        self.assertTrue(errs)

    def test_nc_pin_is_caught(self):
        errs = wire("dht22", "NC", "arduino-uno-r3", "D3")
        self.assertTrue(any("not connected" in e for e in errs), errs)


class Anchors(unittest.TestCase):
    def test_every_component_passes(self):
        errs = []
        for cid, c in C.items():
            check.check_component(cid, c, errs)
            check.check_wiring(cid, c, C, errs)
        self.assertEqual(errs, [])

    def test_pin_missing_from_model_is_caught(self):
        import copy
        c = copy.deepcopy(C["dht22"])
        c["pins"].append(dict(id="GHOST", name="GHOST", kind="gpio", text="not on the model"))
        errs = []
        check.check_component("dht22", c, errs)
        self.assertTrue(any("P__GHOST" in e for e in errs), errs)

    def test_fact_without_source_is_caught(self):
        import copy
        c = copy.deepcopy(C["hc-sr04"])
        c["sources"] = []
        errs = []
        check.check_component("hc-sr04", c, errs)
        self.assertTrue(any("no sources" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
