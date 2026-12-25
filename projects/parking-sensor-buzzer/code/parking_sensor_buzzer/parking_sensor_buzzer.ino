// Parking sensor: an HC-SR04 measures the distance; a Grove buzzer beeps faster as it gets closer.
// Wiring: HC-SR04 VCC -> 5V, TRIG -> D9, ECHO -> D10, GND -> GND_1
//         Grove buzzer VCC -> 5V, SIG -> D6, GND -> GND_2
// Libraries: none. A learning build, not a safety system.

const int TRIG_PIN = 9;
const int ECHO_PIN = 10;
const int BUZZER_PIN = 6;

long readCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);                         // a 10 us pulse starts one measurement
  digitalWrite(TRIG_PIN, LOW);
  long us = pulseIn(ECHO_PIN, HIGH, 30000);      // 30 ms timeout: about 5 m
  if (us == 0) return -1;                        // no echo
  return us / 58;                                // sound takes about 58 us per cm, there and back
}

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  long cm = readCm();
  Serial.println(cm);
  if (cm < 0 || cm > 100) {                      // nothing close: silent
    noTone(BUZZER_PIN);
    delay(100);
    return;
  }
  if (cm < 20) {                                 // very close: steady tone
    tone(BUZZER_PIN, 2300);
    delay(100);
    return;
  }
  long gap = map(cm, 20, 100, 50, 500);          // closer = shorter gap between beeps
  tone(BUZZER_PIN, 2300);
  delay(60);
  noTone(BUZZER_PIN);
  delay(gap);
}
