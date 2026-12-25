// PIR alarm on an ESP32-C3: while the HC-SR501 reports motion, a 2 kHz tone plays on a speaker.
// Wiring: PIR VCC to 5V, OUT to GPIO0, GND to GND. Speaker to GPIO10 through 100 Ohm, and to GND.
const int PIR_PIN = 0;
const int SPEAKER_PIN = 10;
const int ALARM_HZ = 2000;
const int WARMUP_MS = 60000;   // the HC-SR501 needs up to a minute to settle

bool alarmOn = false;

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  ledcAttach(SPEAKER_PIN, ALARM_HZ, 8);
  ledcWrite(SPEAKER_PIN, 0);

  Serial.println("Warming up the PIR sensor");
  delay(WARMUP_MS);
  Serial.println("Armed");
}

void loop() {
  bool motion = digitalRead(PIR_PIN) == HIGH;

  if (motion && !alarmOn) {
    Serial.println("Motion");
    ledcWriteTone(SPEAKER_PIN, ALARM_HZ);
    alarmOn = true;
  } else if (!motion && alarmOn) {
    Serial.println("Clear");
    ledcWrite(SPEAKER_PIN, 0);
    alarmOn = false;
  }
  delay(50);
}
