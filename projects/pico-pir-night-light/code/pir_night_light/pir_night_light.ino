// Motion night light on the Pico. PIR output on GP14 (HIGH = motion), LED on GP15.
// Each motion restarts a 15 second hold timer.
const int PIR_PIN = 14;
const int LAMP_PIN = 15;
const unsigned long HOLD_MS = 15000;

unsigned long lastMotion = 0;
bool seenBefore = false;

void setup() {
  pinMode(PIR_PIN, INPUT);
  pinMode(LAMP_PIN, OUTPUT);
  digitalWrite(LAMP_PIN, LOW);
  Serial.begin(115200);
}

void loop() {
  if (digitalRead(PIR_PIN) == HIGH) {
    lastMotion = millis();
    if (!seenBefore) Serial.println("MOTION");
    seenBefore = true;
  } else {
    seenBefore = false;
  }

  bool lit = lastMotion != 0 && (millis() - lastMotion) < HOLD_MS;
  digitalWrite(LAMP_PIN, lit ? HIGH : LOW);
  delay(50);
}
