// RGB colour mixer: three pots set the red, green and blue brightness of a common-cathode RGB LED.
// Wiring: RGB R -> 220 Ohm -> D9, G -> 220 Ohm -> D10, B -> 220 Ohm -> D11, K -> GND_1
//         pot 1 (red):   CCW -> GND, WIPER -> A0, CW -> 5V
//         pot 2 (green): CCW -> GND, WIPER -> A1, CW -> 5V
//         pot 3 (blue):  CCW -> GND, WIPER -> A2, CW -> 5V

const int RED_PIN = 9;
const int GREEN_PIN = 10;
const int BLUE_PIN = 11;
const int RED_POT = A0;
const int GREEN_POT = A1;
const int BLUE_POT = A2;

void setup() {
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int r = map(analogRead(RED_POT), 0, 1023, 0, 255);
  int g = map(analogRead(GREEN_POT), 0, 1023, 0, 255);
  int b = map(analogRead(BLUE_POT), 0, 1023, 0, 255);

  analogWrite(RED_PIN, r);       // PWM: a larger number is a brighter LED
  analogWrite(GREEN_PIN, g);
  analogWrite(BLUE_PIN, b);

  Serial.print("red ");
  Serial.print(r);
  Serial.print("  green ");
  Serial.print(g);
  Serial.print("  blue ");
  Serial.println(b);
  delay(50);
}
