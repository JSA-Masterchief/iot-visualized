// Send a test byte to the UPDI pin once a second and watch the red TX LED blink on the High Voltage UPDI Friend.
// Wiring: the board is a USB serial programmer: no microcontroller wiring is needed for this test. This sketch only
// sends a byte on the Uno's own serial port so the sketch compiles; to program a chip use the megaTinyCore "Serial UPDI" option.

void setup() {
  Serial.begin(115200);
}

void loop() {
  Serial.write(0x55);
  delay(1000);
}
