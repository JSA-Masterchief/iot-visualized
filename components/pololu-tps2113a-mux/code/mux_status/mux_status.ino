// TPS2113A power multiplexer: report which input feeds OUT.
// Wiring: GND -> Uno GND, STAT -> D2 (open-drain, pulled up to OUT on the board), OUT -> A0.
// STAT drives low when IN1 is selected and is pulled up to OUT when IN2 is selected (product page).
// Power IN1 and IN2 from supplies between 2.8 V and 5.5 V.

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT);
}

void loop() {
  Serial.print(digitalRead(2) ? "IN2 selected, OUT = " : "IN1 selected, OUT = ");
  Serial.println(analogRead(A0) * 5.0 / 1023.0, 2);
  delay(500);
}
