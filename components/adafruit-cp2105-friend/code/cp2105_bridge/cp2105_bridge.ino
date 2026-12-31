// Bridge the computer's serial monitor to the CP2105 Friend's Enhanced port on an ESP32 (Serial1 on GPIO 16 / 17).
// Wiring: ESP32 GPIO 17 (TX) -> board RX, ESP32 GPIO 16 (RX) <- board TX, GND -> GND. The board's 3V pin is not used.
// The ESP32's own USB serial stays the console. Anything typed in a terminal on the CP2105's COM port shows up here.

const int PIN_RX = 16;
const int PIN_TX = 17;

void setup() {
  Serial.begin(115200);
  Serial1.begin(115200, SERIAL_8N1, PIN_RX, PIN_TX);
}

void loop() {
  while (Serial1.available()) Serial.write(Serial1.read());   // from the CP2105 to the console
  while (Serial.available()) Serial1.write(Serial.read());    // from the console to the CP2105
}
