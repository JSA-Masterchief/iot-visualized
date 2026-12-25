// QTR-8A test: read six of the eight analog sensor outputs and print them once per 200 ms.
// Lower values mean more reflection (white surface). Read a white and a black surface to see the range.
// Wiring: VCC -> 5V, GND -> GND, LEDON -> 5V (IR LEDs on), OUT1 -> A0, OUT2 -> A1, OUT3 -> A2,
//         OUT4 -> A3, OUT5 -> A4, OUT6 -> A5. OUT7 and OUT8 are not wired here (the Uno has six analog inputs).
// Use 3.3 V or 5 V on VCC. At 3.3 V, short the 3.3V BYPASS pads on the board.

const int SENSOR_PINS[6] = {A0, A1, A2, A3, A4, A5};

void setup() {
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 6; i++) {
    Serial.print(analogRead(SENSOR_PINS[i]));
    Serial.print(' ');
  }
  Serial.println();
  delay(200);
}
