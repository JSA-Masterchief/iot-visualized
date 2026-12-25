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


class SupplyRules(unittest.TestCase):
    """A part's own supply pin (a battery) wired to the board."""
    def wire(self, bpin, via=None):
        m, b = C["battery-9v"], C["arduino-uno-r3"]
        mp = next(p for p in m["pins"] if p["id"] == "PLUS")
        bp = next(p for p in b["pins"] if p["id"] == bpin)
        return check.check_wire(m, mp, b, bp, {"via": via} if via else {})

    def test_9v_straight_into_analog_is_caught(self):
        self.assertTrue(any("input limit" in e for e in self.wire("A0")))

    def test_9v_through_divider_passes(self):
        self.assertEqual(self.wire("A0", "20 kOhm"), [])

    def test_two_supplies_tied_is_caught(self):
        self.assertTrue(any("two supplies" in e for e in self.wire("5V")))


class UnwiredSupply(unittest.TestCase):
    def test_output_following_an_unwired_supply_is_caught(self):
        m, b = C["tl062"], C["arduino-uno-r3"]
        mp = next(p for p in m["pins"] if p["id"] == "OUTA")
        bp = next(p for p in b["pins"] if p["id"] == "A0")
        errs = check.check_wire(m, mp, b, bp, {"supply_v": None})
        self.assertTrue(any("level is unknown" in e for e in errs), errs)


class PullUps(unittest.TestCase):
    """A signal may go to a supply rail only through a resistor, and only to a rail the board's inputs can take."""
    def pin(self, cid, i):
        return next(p for p in C[cid]["pins"] if p["id"] == i)

    def test_pullup_to_5v_on_uno_is_fine(self):
        d, u = C["dht22"], C["arduino-uno-r3"]
        self.assertEqual(check.check_wire(d, self.pin("dht22", "DATA"), u, self.pin("arduino-uno-r3", "5V"), {"via": "10 kOhm"}), [])

    def test_signal_straight_to_5v_is_caught(self):
        d, u = C["dht22"], C["arduino-uno-r3"]
        errs = check.check_wire(d, self.pin("dht22", "DATA"), u, self.pin("arduino-uno-r3", "5V"), {})
        self.assertTrue(any("is a signal but" in e for e in errs), errs)

    def test_pullup_to_5v_on_esp32_is_caught(self):
        d, e = C["dht22"], C["esp32-devkitc"]
        five = next(p for p in e["pins"] if p["kind"] == "power" and p.get("volts", 0) >= 5)
        errs = check.check_wire(d, self.pin("dht22", "DATA"), e, five, {"via": "10 kOhm"})
        self.assertTrue(any("pull-up" in x for x in errs), errs)


class PartToPartLinks(unittest.TestCase):
    """Project wires between two parts (for example a 74HC595 output driving an LED)."""
    def pins(self, cid, *ids):
        return [next(p for p in C[cid]["pins"] if p["id"] == i) for i in ids]

    def test_led_on_595_needs_resistor(self):
        qa, = self.pins("74hc595", "QA")
        a, = self.pins("led-5mm", "A")
        self.assertTrue(any("series resistor" in e for e in check.check_link(qa, a, {}, 5.0, None)))
        self.assertEqual(check.check_link(qa, a, {"via": "220 Ohm"}, 5.0, None), [])

    def test_ground_only_joins_ground(self):
        qa, = self.pins("74hc595", "QA")
        g, = self.pins("led-5mm", "K")
        gnd, = self.pins("74hc595", "GND")
        self.assertEqual(check.check_link(qa, g, {}, 5.0, None), [])
        self.assertTrue(any("ground" in e for e in check.check_link(qa, gnd, {}, 5.0, None)))


class LedRules(unittest.TestCase):
    def wire(self, mpin, bpin, via=None):
        m, b = C["led-5mm"], C["arduino-uno-r3"]
        mp = next(p for p in m["pins"] if p["id"] == mpin)
        bp = next(p for p in b["pins"] if p["id"] == bpin)
        return check.check_wire(m, mp, b, bp, {"via": via} if via else {})

    def test_led_without_resistor_is_caught(self):
        self.assertTrue(any("resistor" in e for e in self.wire("A", "D9")))

    def test_led_straight_to_5v_is_caught(self):
        self.assertTrue(any("resistor" in e for e in self.wire("A", "5V")))

    def test_led_with_resistor_passes(self):
        self.assertEqual(self.wire("A", "D9", "220 Ohm"), [])

    def test_led_cathode_to_ground_passes(self):
        self.assertEqual(self.wire("K", "GND_1"), [])


class TieRule(unittest.TestCase):
    def test_signal_to_ground_needs_tie(self):
        m, b = C["lcd-1602"], C["arduino-uno-r3"]
        rw = next(p for p in m["pins"] if p["id"] == "RW")
        gnd = next(p for p in b["pins"] if p["id"] == "GND_1")
        self.assertTrue(check.check_wire(m, rw, b, gnd, {}))
        self.assertEqual(check.check_wire(m, rw, b, gnd, {"tie": True}), [])


class LogicLevels(unittest.TestCase):
    def test_ws2812b_from_a_3v3_board_is_caught(self):
        errs = wire("ws2812b", "DIN", "esp32-devkitc", "J3_13")
        self.assertTrue(any("needs" in e and "high" in e for e in errs), errs)

    def test_ws2812b_from_the_uno_passes(self):
        self.assertEqual(wire("ws2812b", "DIN", "arduino-uno-r3", "D6"), [])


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
