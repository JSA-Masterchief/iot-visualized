// Dimmer on the analog-only pin: a knob on A6 sets the brightness of an LED on D9.
// Wiring: knob CCW -> GND_1, WIPER -> A6, CW -> 5V
//         LED anode -> 220 Ohm -> D9 (PWM), cathode -> GND_2
// Libraries: none
// A6 is analog-only on the Nano: analogRead works, digital reads do not.

const int KNOB_PIN = A6;
const int LED_PIN = 9;

void setup() {
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(KNOB_PIN);            // 0 to 1023
  int bright = map(raw, 0, 1023, 0, 255);    // analogWrite takes 0 to 255
  analogWrite(LED_PIN, bright);
  Serial.println(raw);
  delay(50);
}
