// Print the two bq25185 status pads. Both are tied to LEDs on the board: S1 to the red FAULT LED, S2 to the orange CHRG LED.
// Wiring: GND -> GND, S1 -> D2, S2 -> D3, CE -> D4 (left unconnected is also fine; pulling it high disables the chip).
// The pads are read with the Arduino's pullups on, so a low reading means the matching LED is lit.

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT_PULLUP);
  pinMode(3, INPUT_PULLUP);
  pinMode(4, OUTPUT);
  digitalWrite(4, LOW);       // /CE low: chip enabled
}

void loop() {
  Serial.print("FAULT (S1) lit: ");
  Serial.print(digitalRead(2) == LOW ? "yes" : "no");
  Serial.print("   CHRG (S2) lit: ");
  Serial.println(digitalRead(3) == LOW ? "yes" : "no");
  delay(1000);
}
