// Print the raw A0 reading once a second. The shield sends the battery voltage to A0 through a 130 kOhm
// resistor (schematic R6, with jumper J2 closed). The sources do not give the divider ratio with the D1 mini's
// own A0 circuit, so this sketch prints the raw value and does not convert it to volts.

void setup() {
  Serial.begin(115200);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("A0 raw: ");
  Serial.println(raw);
  delay(1000);
}
