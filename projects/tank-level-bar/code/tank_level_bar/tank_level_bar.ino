// Water tank level bar: the HC-SR04 on the lid measures down to the water; five LEDs show the level.
// Wiring: HC-SR04 VCC -> 5V, GND -> GND_1, TRIG -> D2, ECHO -> D3
//         LEDs on D4..D8 through 220 Ohm each, cathodes to GND_2
// TANK_CM: distance from the sensor to the bottom of the empty tank. Measure yours.

const int TRIG = 2;
const int ECHO = 3;
const int LEDS[5] = {4, 5, 6, 7, 8};
const float TANK_CM = 40.0;

float readCm() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  unsigned long us = pulseIn(ECHO, HIGH, 30000UL);
  if (us == 0) return TANK_CM;          // no echo: treat as empty
  return us / 58.0;
}

void setup() {
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  for (int i = 0; i < 5; i++) pinMode(LEDS[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  float distance = readCm();
  float full = (TANK_CM - distance) / TANK_CM;     // 0.0 empty, 1.0 full
  full = constrain(full, 0.0, 1.0);
  int lit = (int)(full * 5.0 + 0.001);            // 0 to 5 LEDs

  for (int i = 0; i < 5; i++) digitalWrite(LEDS[i], i < lit);
  Serial.print(distance, 1);
  Serial.print(" cm, LEDs lit: ");
  Serial.println(lit);
  delay(500);
}
