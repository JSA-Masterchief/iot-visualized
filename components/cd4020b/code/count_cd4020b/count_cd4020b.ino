// CD4020B: give 16 clock pulses and read Q4 (pin 7), which is bit 3 of the count.
// Expected: Q4 is LOW for pulses 1 to 7, HIGH for 8 to 15, and LOW again at 16.
// Wiring: CLOCK (10) <- D2, RESET (11) <- D3, Q4 (7) -> D4, VDD (16) -> 5V, VSS (8) -> GND.

const int CLK = 2;
const int RST = 3;
const int Q4 = 4;

void pulseReset() {
  digitalWrite(RST, HIGH);
  delay(2);
  digitalWrite(RST, LOW);
  delay(2);
}

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  pinMode(Q4, INPUT);
  digitalWrite(CLK, HIGH);   // idle HIGH: each falling edge is one count
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  pulseReset();
  for (int pulse = 1; pulse <= 16; pulse++) {
    digitalWrite(CLK, LOW);  // falling edge: one count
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
