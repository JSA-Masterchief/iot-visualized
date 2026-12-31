// Clap lamp on a Seeed XIAO RP2350. Sound sensor on D0 (analog), LED on D1.
// The LED lights when the reading passes TRIGGER and stays on for HOLD_MS after.
const int SOUND_PIN = D0;
const int LAMP_PIN = D1;
const int TRIGGER = 400;      // calibrate: quiet room reads lower
const unsigned long HOLD_MS = 2000;

unsigned long lastLoud = 0;

void setup() {
  pinMode(LAMP_PIN, OUTPUT);
  analogReadResolution(10);
  Serial.begin(115200);
}

void loop() {
  int level = analogRead(SOUND_PIN);
  if (level > TRIGGER) lastLoud = millis();
  bool on = (millis() - lastLoud) < HOLD_MS;
  digitalWrite(LAMP_PIN, on ? HIGH : LOW);
  Serial.println(level);
  delay(20);
}
