// Motion chirp on an M5AtomS3 Lite: PIR on G5, buzzer on G6, LED on G2 (through 220 Ohm).
const int PIR_PIN = 5;
const int BUZZ_PIN = 6;
const int LED_PIN = 2;
const unsigned long SHOW_MS = 2000;
const unsigned long QUIET_MS = 5000;
unsigned long shownAt = 0;
unsigned long lastEvent = 0;

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  delay(30000);                       // the PIR settles
}

void loop() {
  if (digitalRead(PIR_PIN) == HIGH && millis() - lastEvent > QUIET_MS) {
    lastEvent = millis();
    shownAt = millis();
    digitalWrite(LED_PIN, HIGH);
    tone(BUZZ_PIN, 1800, 120);
    delay(160);
    tone(BUZZ_PIN, 2400, 120);
    Serial.println("motion");
  }
  if (shownAt != 0 && millis() - shownAt > SHOW_MS) {
    digitalWrite(LED_PIN, LOW);
    shownAt = 0;
  }
  delay(30);
}
