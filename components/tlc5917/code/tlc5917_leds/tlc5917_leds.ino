// @TITLE@
// Shift 8 bits into the driver, latch them, and alternate two patterns. Each HIGH bit turns that LED on.
// Wiring: SDI -> D11, CLK -> D13, LE -> D10, OE tied to GND (outputs enabled), VDD -> 5V, GND -> GND.
// LED anodes go to the LED supply (VLED, up to 20 V); each LED cathode goes to an OUTn pin through the LED.
// R-EXT needs a resistor to GND to set the current (see the datasheet formula); it is not in this model.

const int SDI_PIN = 11;
const int CLK_PIN = 13;
const int LE_PIN = 10;

void setup() {
  pinMode(SDI_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(LE_PIN, OUTPUT);
  digitalWrite(LE_PIN, LOW);
}

void showPattern(byte bits) {
  shiftOut(SDI_PIN, CLK_PIN, MSBFIRST, bits);
  digitalWrite(LE_PIN, HIGH);          // LE high: shift register moves to the latches
  digitalWrite(LE_PIN, LOW);           // LE low: the latches hold the data
}

void loop() {
  showPattern(0xAA);                   // alternate LEDs
  delay(500);
  showPattern(0x55);
  delay(500);
}
