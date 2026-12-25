// CD4060B: use the chip as a divider. Give 16 external pulses to pin 11 and read Q4 (pin 7).
// Wiring: CLOCK (11) <- D2, RESET (12) <- D3, Q4 (7) -> D4, VDD (16) -> 5V, VSS (8) -> GND.
// Oscillator pins 9 and 10 are left open (no RC or crystal fitted).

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
    digitalWrite(CLK, LOW);  // negative transition: one count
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
