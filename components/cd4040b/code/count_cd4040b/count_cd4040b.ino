// CD4040B: give 16 clock pulses and read Q4 (pin 5), which is bit 3 of the count.
// Wiring: CLOCK (10) <- D2, RESET (11) <- D3, Q4 (5) -> D4, VDD (16) -> 5V, VSS (8) -> GND.

const int CLK = 2;
const int RST = 3;
const int Q4 = 4;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  pinMode(Q4, INPUT);
  digitalWrite(CLK, HIGH);
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RST, HIGH);   // clear
  delay(2);
  digitalWrite(RST, LOW);
  for (int pulse = 1; pulse <= 16; pulse++) {
    digitalWrite(CLK, LOW);
    delay(2);
    digitalWrite(CLK, HIGH);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print("  Q4 = ");
    Serial.println(digitalRead(Q4));
  }
  delay(3000);
}
