// Wiring check for a Waveshare e-Paper module: pulse RST low then high and print the BUSY level.
// Library-free: it does not draw anything. Use Waveshare's demo code (E-Paper_code) to show an image.
// Wiring is the wiki's Arduino UNO table: DIN D11, CLK D13, CS D10, DC D9, RST D8, BUSY D7, PWR D6.
const int PIN_CS = 10;
const int PIN_DC = 9;
const int PIN_RST = 8;
const int PIN_BUSY = 7;
const int PIN_PWR = 6;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_CS, OUTPUT);
  pinMode(PIN_DC, OUTPUT);
  pinMode(PIN_RST, OUTPUT);
  pinMode(PIN_BUSY, INPUT);
  pinMode(PIN_PWR, OUTPUT);
  digitalWrite(PIN_PWR, HIGH);
  digitalWrite(PIN_CS, HIGH);
  digitalWrite(PIN_DC, HIGH);
  digitalWrite(PIN_RST, HIGH);
  delay(50);
  digitalWrite(PIN_RST, LOW);
  delay(10);
  digitalWrite(PIN_RST, HIGH);
  delay(200);
  Serial.println("Reset pulse sent.");
}

void loop() {
  Serial.print("BUSY pin reads ");
  Serial.println(digitalRead(PIN_BUSY));
  delay(1000);
}
