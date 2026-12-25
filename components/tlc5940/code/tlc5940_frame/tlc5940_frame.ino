// TLC5940 frame shift. Sends 16 channels x 12 bits = 192 bits, MSB first, then pulses XLAT.
// Wiring: SIN (26) on D11, SCLK (25) on D13, XLAT (24) on D10, BLANK (23) on D9.
// GSCLK (18) must get its own clock for the PWM to light the LEDs (see the datasheet timing figure).
// The channel order inside the frame comes from the datasheet timing figure; this sketch sends channel 15 first. Check that figure.
const int SIN_PIN = 11;
const int SCLK_PIN = 13;
const int XLAT_PIN = 10;
const int BLANK_PIN = 9;

void sendFrame(const unsigned int gs[16]) {
  digitalWrite(BLANK_PIN, HIGH);               // outputs off while loading
  for (int ch = 15; ch >= 0; ch--) {
    for (int b = 11; b >= 0; b--) {
      digitalWrite(SIN_PIN, (gs[ch] >> b) & 1);
      digitalWrite(SCLK_PIN, HIGH);
      digitalWrite(SCLK_PIN, LOW);
    }
  }
  digitalWrite(XLAT_PIN, HIGH);                // level-triggered latch pulse
  digitalWrite(XLAT_PIN, LOW);
  digitalWrite(BLANK_PIN, LOW);                // outputs follow the new data
}

void setup() {
  Serial.begin(9600);
  pinMode(SIN_PIN, OUTPUT);
  pinMode(SCLK_PIN, OUTPUT);
  pinMode(XLAT_PIN, OUTPUT);
  pinMode(BLANK_PIN, OUTPUT);
  digitalWrite(XLAT_PIN, LOW);
  digitalWrite(BLANK_PIN, HIGH);
}

void loop() {
  unsigned int gs[16];
  for (int i = 0; i < 16; i++) {
    gs[i] = (unsigned int)(i * 256) & 0xFFF;   // a brightness ramp
  }
  sendFrame(gs);
  Serial.println("frame sent");
  delay(1000);
}
