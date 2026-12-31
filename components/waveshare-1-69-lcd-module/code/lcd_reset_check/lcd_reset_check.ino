// Wiring check for an SPI display: pulse RST low then high, then turn the backlight on.
// Library-free: it does not draw anything. Add the panel's driver library to draw text or images.
const int PIN_RST = 8;
const int PIN_DC = 9;
const int PIN_CS = 10;
const int PIN_BL = 6;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_RST, OUTPUT);
  pinMode(PIN_DC, OUTPUT);
  pinMode(PIN_CS, OUTPUT);
  pinMode(PIN_BL, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  digitalWrite(PIN_DC, HIGH);
  digitalWrite(PIN_RST, HIGH);
  delay(50);
  digitalWrite(PIN_RST, LOW);
  delay(100);
  digitalWrite(PIN_RST, HIGH);
  delay(100);
  digitalWrite(PIN_BL, HIGH);
  Serial.println("Reset pulse sent. Backlight on.");
}

void loop() {}
