// TLC5947: light OUT0 to OUT3 at different brightness levels.
// 24 channels x 12 bits = 288 bits, shifted in on SIN with SCLK (OUT23 first, OUT0 last), then XLAT is pulsed to latch.
// BLANK low enables the outputs (datasheet pin functions).
// Wiring: SIN -> D11, SCLK -> D13, XLAT -> D10, BLANK -> D9, VCC -> 5V, GND -> GND, a resistor from IREF to GND.
// Put LEDs between V+ (the LED supply) and OUTn: the outputs sink current.

const int SIN = 11;
const int SCLK = 13;
const int XLAT = 10;
const int BLANK = 9;

void setup() {
  pinMode(SIN, OUTPUT);
  pinMode(SCLK, OUTPUT);
  pinMode(XLAT, OUTPUT);
  pinMode(BLANK, OUTPUT);
  digitalWrite(BLANK, HIGH);
  uint16_t gs[24] = {0};
  gs[0] = 4095; gs[1] = 2048; gs[2] = 1024; gs[3] = 256;
  for (int ch = 23; ch >= 0; ch--) {
    for (int b = 11; b >= 0; b--) {
      digitalWrite(SIN, (gs[ch] >> b) & 1);
      digitalWrite(SCLK, HIGH);
      digitalWrite(SCLK, LOW);
    }
  }
  digitalWrite(XLAT, HIGH);
  digitalWrite(XLAT, LOW);
  digitalWrite(BLANK, LOW);
}

void loop() {}
