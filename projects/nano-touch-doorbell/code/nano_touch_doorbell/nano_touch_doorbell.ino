// Touch to ring: the touch pad goes HIGH when touched; each touch rings the buzzer once.
// Wiring: touch VCC -> 5V, GND -> GND_1, SIG -> D2
//         Grove buzzer VCC -> 5V, GND -> GND_2, SIG -> D6
// Libraries: none

const int TOUCH_PIN = 2;
const int BUZZER_PIN = 6;

void setup() {
  pinMode(TOUCH_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
}

void loop() {
  if (digitalRead(TOUCH_PIN) == HIGH) {         // touched
    tone(BUZZER_PIN, 880);
    delay(300);
    noTone(BUZZER_PIN);
    while (digitalRead(TOUCH_PIN) == HIGH) {}   // wait for the finger to lift
    delay(300);
  }
}
