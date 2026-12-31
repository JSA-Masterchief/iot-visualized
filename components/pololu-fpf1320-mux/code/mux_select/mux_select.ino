// FPF1320 power multiplexer: choose the source with SEL and read VOUT.
// Wiring: GND -> Uno GND, SEL -> D2, VOUT -> A0. Put one 1.5 V to 5.5 V supply on VINA and the other on VINB
// (leave USB unplugged if VINB is used: it is tied to VBUS by default).
// Driving SEL low selects VINA, high selects VINB (product page).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
}

void loop() {
  digitalWrite(2, LOW);                 // VINA
  delay(1000);
  Serial.print("VINA selected, VOUT = ");
  Serial.println(analogRead(A0) * 5.0 / 1023.0, 2);
  digitalWrite(2, HIGH);                // VINB
  delay(1000);
  Serial.print("VINB selected, VOUT = ");
  Serial.println(analogRead(A0) * 5.0 / 1023.0, 2);
}
