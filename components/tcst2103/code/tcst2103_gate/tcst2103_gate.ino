// TCST2103 wiring: LED anode (A) -> 5 V through 220 Ohm, LED cathode (K) -> GND.
// Phototransistor: C -> 5 V, E -> A0 and E -> GND through 10 kOhm.
// Prints a 0-1023 reading every 300 ms. Blocking the slot makes the number go down.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int reading = analogRead(A0);
  Serial.print("slot: ");
  Serial.println(reading);
  delay(300);
}
