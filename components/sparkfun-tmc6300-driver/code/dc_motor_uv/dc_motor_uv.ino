// SparkFun TMC6300 three-phase driver: run a small brushed DC motor between phases U and V, no library.
// Wiring: VIO -> 5V (this pin also enables the chip), GND -> GND, UH -> D9, UL -> D8, VH -> D10, VL -> D7, WH -> GND, WL -> GND.
// Power VIN (2 V to 11 V) from the motor supply, with its ground joined to the Uno's. Motor across U and V.
// Never switch the high and low side of one phase on together. Here one phase is high while the other is low.

const int UH = 9, UL = 8, VH = 10, VL = 7;

void allOff() {
  digitalWrite(UH, LOW); digitalWrite(UL, LOW);
  digitalWrite(VH, LOW); digitalWrite(VL, LOW);
}

void setup() {
  pinMode(UH, OUTPUT); pinMode(UL, OUTPUT);
  pinMode(VH, OUTPUT); pinMode(VL, OUTPUT);
  allOff();
}

void loop() {
  allOff();
  digitalWrite(VL, HIGH);         // V side pulled to ground
  analogWrite(UH, 150);           // U side pulsed to the supply
  delay(2000);
  analogWrite(UH, 0);
  allOff();
  delay(500);
  digitalWrite(UL, HIGH);         // reverse
  analogWrite(VH, 150);
  delay(2000);
  analogWrite(VH, 0);
  allOff();
  delay(500);
}
