"""tools/build_sim.py esp32_pin_modes(): the pin directions the ESP32 browser simulator is told, read from a sketch's source."""
import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_sim  # noqa: E402


class PinModes(unittest.TestCase):
    def test_pinmode_and_constants(self):
        src = """
        const int BUTTON_PIN = 17;
        #define LED 25
        constexpr uint8_t BUZ = 14;
        void setup() { pinMode(BUTTON_PIN, INPUT_PULLUP); pinMode(LED, OUTPUT); pinMode(GPIO_NUM_4, INPUT); ledcAttach(BUZ, 2000, 8); }
        """
        self.assertEqual(build_sim.esp32_pin_modes(src), {"4": "in", "14": "out", "17": "pullup", "25": "out"})

    def test_writes_imply_output_but_never_override_an_input(self):
        src = "const int A = 2; const int B = 5; void f() { digitalWrite(A, HIGH); analogWrite(B, 3); pinMode(B, INPUT); servo.attach(13); }"
        self.assertEqual(build_sim.esp32_pin_modes(src), {"2": "out", "5": "in", "13": "out"})

    def test_unknown_names_are_ignored(self):
        self.assertEqual(build_sim.esp32_pin_modes("void f() { pinMode(somePin, OUTPUT); }"), {})

    def test_touch_pins_baud_and_blockers(self):
        src = "const int T = 32; void f() { Serial.begin(115200); touchRead(T); touchRead(4); }"
        self.assertEqual(build_sim.esp32_touch_pins(src), [32, 4])
        self.assertEqual(build_sim.serial_baud(src), 115200)
        self.assertIsNone(build_sim.serial_baud("void f() {}"))
        self.assertIn("Wi-Fi", build_sim.esp32_blocker("#include <WiFi.h>"))
        self.assertIsNone(build_sim.esp32_blocker("#include <Wire.h>", ["bme280"], {"bme280"}))
        self.assertIn("sht31", build_sim.esp32_blocker("#include <Wire.h>", ["sht31"], {"bme280"}))

    def test_the_shim_wraps_every_function_the_flags_name(self):
        shim = "\n".join(f.read_text(encoding="utf-8") for f in build_sim.ESP32_SHIMS)
        self.assertEqual(len(build_sim.ESP32_SHIMS), 2)
        for f in build_sim.ESP32_WRAP:
            self.assertIn("__wrap_" + f, shim)


if __name__ == "__main__":
    unittest.main()
