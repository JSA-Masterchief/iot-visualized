// Stair light: fades an LED on when it is dark AND someone walks past.
// Wiring: PIR VCC -> 5V, GND -> GND_1, SIG -> D2
//         light sensor VCC -> 5V, GND -> GND_2, SIG -> A0
//         LED anode -> 220 Ohm -> D9 (PWM), cathode -> GND_3
// Set DARK_BELOW from your own readings: the Serial Monitor shows the light level.

const int PIR = 2;
const int LUX = A0;
const int STEP_LED = 9;
const int DARK_BELOW = 400;     // example threshold; replace with your reading between bright and dark
const int ON_SECONDS = 10;

void setup() {
  pinMode(PIR, INPUT);
  pinMode(STEP_LED, OUTPUT);
  Serial.begin(9600);
}

void fade(int from, int to) {
  int step = (to > from) ? 1 : -1;
  for (int b = from; b != to; b += step) {
    analogWrite(STEP_LED, b);
    delay(8);
  }
  analogWrite(STEP_LED, to);
}

void loop() {
  int light = analogRead(LUX);
  Serial.println(light);
  if (light < DARK_BELOW && digitalRead(PIR) == HIGH) {
    fade(0, 255);
    delay(ON_SECONDS * 1000UL);
    fade(255, 0);
    delay(2000);                  // the PIR's hold time: do not retrigger at once
  }
  delay(100);
}
