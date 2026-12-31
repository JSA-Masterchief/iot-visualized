// Motion night light on a DFRobot FireBeetle ESP32.
// Grove PIR on D2 (GPIO25), Grove light sensor on A0 (GPIO36), LED on D3 (GPIO26).
// The light sensor reads higher in brighter light, so "dark" is a low reading.

const int PIR_PIN = 25;
const int LIGHT_PIN = 36;
const int LAMP_PIN = 26;
const int DARK_LEVEL = 1500;      // raw ADC value below this counts as dark (calibrate)
const unsigned long HOLD_MS = 15000;

unsigned long lampUntil = 0;

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  pinMode(LAMP_PIN, OUTPUT);
  digitalWrite(LAMP_PIN, LOW);
}

void loop() {
  int light = analogRead(LIGHT_PIN);
  bool motion = digitalRead(PIR_PIN) == HIGH;
  bool dark = light < DARK_LEVEL;

  if (motion && dark) {
    lampUntil = millis() + HOLD_MS;   // each new movement restarts the 15 s
  }
  bool on = millis() < lampUntil;
  digitalWrite(LAMP_PIN, on ? HIGH : LOW);

  Serial.printf("light=%d dark=%d motion=%d lamp=%d\n", light, dark, motion, on);
  delay(500);
}
