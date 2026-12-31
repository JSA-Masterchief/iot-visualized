// Parking beeper on an ESP32-S2 with a Grove ultrasonic ranger (one signal pin).
// Wiring: ranger SIG on GPIO8, buzzer PLUS on GPIO9 (MINUS to GND), red LED anode on GPIO10 through 220 Ohm.
const int SIG_PIN = 8;
const int BUZZ_PIN = 9;
const int STOP_LED = 10;

long readCm() {
  pinMode(SIG_PIN, OUTPUT);           // send a 5 microsecond trigger pulse
  digitalWrite(SIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(SIG_PIN, HIGH);
  delayMicroseconds(5);
  digitalWrite(SIG_PIN, LOW);
  pinMode(SIG_PIN, INPUT);            // then listen for the echo pulse
  long us = pulseIn(SIG_PIN, HIGH, 30000);
  if (us == 0) return -1;             // nothing came back
  return us / 58;                     // sound travels about 58 microseconds per cm, there and back
}

void setup() {
  Serial.begin(115200);
  pinMode(STOP_LED, OUTPUT);
  digitalWrite(STOP_LED, LOW);
}

void loop() {
  long cm = readCm();
  Serial.print("distance cm: ");
  Serial.println(cm);

  if (cm > 0 && cm < 15) {            // very close: steady tone and red light
    tone(BUZZ_PIN, 2000);
    digitalWrite(STOP_LED, HIGH);
    delay(200);
  } else if (cm > 0 && cm < 50) {     // close: beeps get faster as the wall gets nearer
    digitalWrite(STOP_LED, LOW);
    tone(BUZZ_PIN, 1500, 80);
    delay(cm * 6);
  } else {
    noTone(BUZZ_PIN);
    digitalWrite(STOP_LED, LOW);
    delay(200);
  }
}
