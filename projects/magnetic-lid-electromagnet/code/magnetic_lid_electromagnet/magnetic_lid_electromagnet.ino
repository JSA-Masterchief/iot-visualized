// Electromagnet lid latch: the magnet holds while the lid is shut; the button releases it for 5 seconds.
// Wiring: magnetic switch VCC -> 5V, GND -> GND_1, SIG -> D9 (HIGH when the lid's magnet is close)
//         electromagnet VCC -> 5V, GND -> GND_2, SIG -> D8
//         release button leg 1a -> D6, diagonal leg 2b -> GND_1
// Libraries: none

const int REED_PIN = 9;
const int MAGNET_PIN = 8;
const int BUTTON_PIN = 6;
const unsigned long RELEASE_MS = 5000;
unsigned long releaseUntil = 0;
bool lastHold = false;

void setup() {
  Serial.begin(9600);
  pinMode(REED_PIN, INPUT);
  pinMode(MAGNET_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
}

void loop() {
  if (digitalRead(BUTTON_PIN) == LOW) {
    delay(30);
    if (digitalRead(BUTTON_PIN) == LOW) {
      releaseUntil = millis() + RELEASE_MS;
      while (digitalRead(BUTTON_PIN) == LOW) {}
    }
  }

  bool lidShut = digitalRead(REED_PIN) == HIGH;
  bool released = millis() < releaseUntil;
  bool hold = lidShut && !released;      // hold only while the lid is shut and not released
  digitalWrite(MAGNET_PIN, hold ? HIGH : LOW);

  if (hold != lastHold) {
    Serial.println(hold ? "latched" : "released");
    lastHold = hold;
  }
  delay(20);
}
