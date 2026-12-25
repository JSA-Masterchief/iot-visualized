// Zener voltage reader. The circuit: a battery's + through a 1 kOhm resistor to the node A0;
// the zener's cathode at that node, its anode to GND. The zener holds the node at its voltage.
// Only use this on a part whose zener voltage is below the Uno's 5 V analog input limit.

const int SENSE = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(SENSE);
  float v = raw * 5.0 / 1023.0;
  Serial.print("node volts: ");
  Serial.println(v, 2);
  delay(500);
}
