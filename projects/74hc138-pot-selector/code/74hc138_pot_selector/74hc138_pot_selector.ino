// Pot picks one of eight LEDs: the 74HC138 decodes a 3-bit number into one active-low output.
// Wiring: 74HC138 A -> D2, B -> D3, C -> D4, G1 -> 5V, G2A -> GND_1, G2B -> GND_1, VCC -> 5V, GND -> GND_2
//         each LED: anode -> 5V through 220 Ohm, cathode -> Y0..Y7 in order
//         pot CCW -> GND_1, CW -> 5V, WIPER -> A0
// Libraries: none

const int ADDR_PINS[3] = {2, 3, 4};     // A (bit 0), B (bit 1), C (bit 2)

void setup() {
  Serial.begin(9600);
  for (int bit = 0; bit < 3; bit++) {
    pinMode(ADDR_PINS[bit], OUTPUT);
  }
}

void loop() {
  int knob = analogRead(A0);            // 0 to 1023
  int index = map(knob, 0, 1023, 0, 7); // which output to select
  index = constrain(index, 0, 7);

  for (int bit = 0; bit < 3; bit++) {
    digitalWrite(ADDR_PINS[bit], (index >> bit) & 1);
  }

  Serial.print("LED ");
  Serial.println(index);
  delay(50);
}
