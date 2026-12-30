// Candle flicker: an LED on PWM pin D9 flickers at random; a pot on A0 sets how wild it gets.
// Wiring: LED anode -> 220 Ohm -> D9, cathode -> GND_1
//         pot CCW -> GND_1, wiper -> A0, CW -> 5V

const int CANDLE = 9;
const int POT = A0;

void setup() {
  pinMode(CANDLE, OUTPUT);
  randomSeed(analogRead(A5));      // A5 is not wired, so its noise gives a new seed each time
}

void loop() {
  int wildness = analogRead(POT);             // 0 = steady, 1023 = wild
  int range = map(wildness, 0, 1023, 0, 200);
  int level = 180 - random(0, range + 1);     // brightness dips below a base of 180
  analogWrite(CANDLE, level);
  delay(random(30, 120));                     // each flicker lasts 30 to 120 ms
}
