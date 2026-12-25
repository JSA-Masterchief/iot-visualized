// Pulse the RST line of the Pico-OLED-1.3 (GP12, reset is active low) and print a message after each pulse.
// The display is SPI by default: DC is GP8, CS is GP9, SCK is GP10 and MOSI is GP11 (wiki pin table).
// This sketch does not send any display commands, so it only shows that the reset line responds.
// No library is used.

const int PIN_DC = 8;
const int PIN_CS = 9;
const int PIN_RST = 12;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_DC, OUTPUT);
  pinMode(PIN_CS, OUTPUT);
  pinMode(PIN_RST, OUTPUT);
  digitalWrite(PIN_CS, HIGH);    // chip select is active low: keep the display deselected
  digitalWrite(PIN_DC, HIGH);
  digitalWrite(PIN_RST, HIGH);
}

void loop() {
  digitalWrite(PIN_RST, LOW);    // reset pulse
  delay(10);
  digitalWrite(PIN_RST, HIGH);
  Serial.println("RST pulsed on GP12");
  delay(1000);
}
