// Motion doorbell on a Feather ESP32-S2: PIR on pin 6, passive buzzer on pin 5, lamp on pin 9 (through 220 Ohm).
const int PIR_PIN = 6;
const int BUZZ_PIN = 5;
const int LAMP_PIN = 9;
const unsigned long LAMP_MS = 3000;
const unsigned long QUIET_MS = 5000;
const int CHIME[4] = {1319, 1047, 1175, 784};    // a short falling tune

unsigned long lastChime = 0;
unsigned long lampOffAt = 0;

void playChime() {
  for (int i = 0; i < 4; i++) {
    tone(BUZZ_PIN, CHIME[i], 220);
    delay(260);
  }
  noTone(BUZZ_PIN);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  pinMode(LAMP_PIN, OUTPUT);
  digitalWrite(LAMP_PIN, LOW);
  delay(30000);                                  // let the PIR settle
}

void loop() {
  if (digitalRead(PIR_PIN) == HIGH && millis() - lastChime > QUIET_MS) {
    lastChime = millis();
    lampOffAt = millis() + LAMP_MS;
    digitalWrite(LAMP_PIN, HIGH);
    Serial.println("someone is at the door");
    playChime();
  }
  if (lampOffAt != 0 && millis() > lampOffAt) {
    digitalWrite(LAMP_PIN, LOW);
    lampOffAt = 0;
  }
  delay(50);
}
