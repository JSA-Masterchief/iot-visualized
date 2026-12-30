// Colour roulette: an RGB LED spins through random colours on a button press, then stops.
// Wiring: R -> 220 Ohm -> D9, G -> 220 Ohm -> D10, B -> 220 Ohm -> D11, K -> GND_1
//         spin button on D2 (other leg to GND_2)
// All three colour pins are PWM pins on an Uno.

const int RED_PIN = 9;
const int GREEN_PIN = 10;
const int BLUE_PIN = 11;
const int SPIN = 2;

void showColor(int r, int g, int b) {
  analogWrite(RED_PIN, r);
  analogWrite(GREEN_PIN, g);
  analogWrite(BLUE_PIN, b);
}

void setup() {
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  pinMode(SPIN, INPUT_PULLUP);
  randomSeed(analogRead(A5));
  showColor(0, 0, 0);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(SPIN) == LOW) {
    delay(30);
    for (int i = 0; i < 20; i++) {                 // spin, slowing down
      showColor(random(256), random(256), random(256));
      delay(30 + i * 10);
    }
    int r = random(256), g = random(256), b = random(256);
    showColor(r, g, b);
    Serial.print("colour: ");
    Serial.print(r);
    Serial.print(", ");
    Serial.print(g);
    Serial.print(", ");
    Serial.println(b);
    while (digitalRead(SPIN) == LOW) delay(10);
  }
  delay(10);
}
