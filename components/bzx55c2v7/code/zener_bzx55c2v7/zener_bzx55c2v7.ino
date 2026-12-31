// Read the voltage across a zener on A0.
// Wiring: 5V -> 1 kOhm -> zener cathode (band) and A0; zener anode -> GND.
// A zener above about 4.7 V barely conducts from a 5 V supply, so the reading sits below its nominal voltage.
// Zeners of 5.1 V and above are only useful here as a way to see the knee; use a higher supply for a real test.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("node volts: ");
  Serial.println(v, 2);
  delay(500);
}
