// Wiring check for an SPI OLED: pulse RST low then high. The OLED has no backlight pin.
// Library-free: it does not draw anything. Add the panel's driver library to draw text or images.
const int PIN_RST = 8;
const int PIN_DC = 9;
const int PIN_CS = 10;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_RST, OUTPUT);
  pinMode(PIN_DC, OUTPUT);
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  digitalWrite(PIN_DC, HIGH);
  digitalWrite(PIN_RST, HIGH);
  delay(50);
  digitalWrite(PIN_RST, LOW);
  delay(100);
  digitalWrite(PIN_RST, HIGH);
  delay(100);
  Serial.println("Reset pulse sent.");
}

void loop() {}
