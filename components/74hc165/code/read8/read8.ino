// 74HC165: read eight switches on three pins.
// Wiring: SH/LD -> D8, CLK -> D12, QH -> D11, CLK INH -> GND, SER -> GND, VCC -> 5V
//         each input A..H -> switch to 5V, with 10 kOhm to GND

const int LOAD = 8, CLOCK = 12, DATA = 11;

void setup() {
  pinMode(LOAD, OUTPUT); pinMode(CLOCK, OUTPUT); pinMode(DATA, INPUT);
  digitalWrite(CLOCK, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(LOAD, LOW);  delayMicroseconds(5);   // copy the inputs in
  digitalWrite(LOAD, HIGH); delayMicroseconds(5);
  byte v = shiftIn(DATA, CLOCK, MSBFIRST);         // H first
  for (int b = 7; b >= 0; b--) Serial.print(bitRead(v, b));
  Serial.println();
  delay(250);
}
