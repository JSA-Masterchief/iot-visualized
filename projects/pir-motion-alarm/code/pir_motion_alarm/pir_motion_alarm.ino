// PIR motion alarm: when the SEN0018 sees movement on D2, the Grove buzzer on D6 sounds.
// Wiring: PIR OUT -> D2, VCC -> 5V, GND -> GND_1
//         buzzer SIG -> D6, VCC -> 5V, GND -> GND_2
// The component notes say the output goes LOW on motion, so LOW counts as motion here.

const int PIR_PIN = 2;
const int BUZZER_PIN = 6;
const unsigned long ALARM_MS = 1000;     // sound for one second after each motion
const int BUZZER_HZ = 2300;              // the buzzer is loudest near 2300 Hz

unsigned long alarmUntil = 0;
int last = HIGH;

void setup() {
  pinMode(PIR_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  Serial.begin(9600);
  delay(2000);                           // let the sensor settle after power-up
  Serial.println("armed");
}

void loop() {
  int now = digitalRead(PIR_PIN);
  if (now != last) {
    last = now;
    if (now == LOW) {                    // motion seen
      Serial.println("motion");
      alarmUntil = millis() + ALARM_MS;
    }
  }

  if (millis() < alarmUntil) {
    tone(BUZZER_PIN, BUZZER_HZ);
  } else {
    noTone(BUZZER_PIN);
  }
}
