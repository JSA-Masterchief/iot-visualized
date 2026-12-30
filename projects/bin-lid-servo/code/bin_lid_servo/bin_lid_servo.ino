// Hands-free bin lid: a hand within 15 cm opens the lid for 4 seconds.
// Wiring: HC-SR04 VCC -> 5V, TRIG -> D2, ECHO -> D3, GND -> GND_1
//         servo SIG -> D6, VCC -> 5V, GND -> GND_2
//         LED anode -> 220 Ohm -> D8, cathode -> GND_3
// Library: Servo

#include <Servo.h>

const int TRIG = 2;
const int ECHO = 3;
const int SERVO_PIN = 6;
const int LED_PIN = 8;
const float OPEN_CM = 15.0;
Servo lid;

float readCm() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  unsigned long us = pulseIn(ECHO, HIGH, 30000UL);   // give up after 30 ms
  if (us == 0) return 999.0;                         // no echo: nothing close
  return us / 58.0;
}

void setup() {
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(TRIG, LOW);
  lid.attach(SERVO_PIN);
  lid.write(0);
}

void loop() {
  if (readCm() < OPEN_CM) {
    lid.write(90);
    digitalWrite(LED_PIN, HIGH);
    delay(4000);
    lid.write(0);
    digitalWrite(LED_PIN, LOW);
    delay(500);
  }
  delay(100);
}
