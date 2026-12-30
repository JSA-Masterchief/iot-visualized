// Read the Grove 80 cm infrared proximity sensor on A1 and print its voltage.
// The wiki: the output is about 0.25 V to 0.5 V at 80 cm, and the curve is not linear. Convert with the wiki's graph.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A1.

const int IR_PIN = A1;
const float ADC_REF = 5.0;   // the wiki's sketch assumes a 5 V reference on the Uno

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(IR_PIN);
  float volts = raw * ADC_REF / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(200);
}
