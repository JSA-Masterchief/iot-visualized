// 74HC4020: send clock pulses and check that Q1 and Q4 match bits 0 and 3 of the count.
// Wiring: CP -> D2 (clock from the Uno), MR -> D5 (reset at start), Q1 -> D3 (divide by 2), Q4 -> D4 (divide by 16),
// VCC -> 5V, GND -> GND. Q1 is bit 0 of the count and Q4 is bit 3.

const int CLK = 2, Q1_PIN = 3, Q4_PIN = 4, MR_PIN = 5;
long total = 0;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, HIGH);      // idle HIGH: each LOW pulse is one falling edge
  pinMode(MR_PIN, OUTPUT);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q4_PIN, INPUT);

  digitalWrite(MR_PIN, HIGH);   // reset all stages to 0
  delayMicroseconds(10);
  digitalWrite(MR_PIN, LOW);
}

void loop() {
  for (int n = 0; n < 40; n++) {
    digitalWrite(CLK, LOW);     // falling edge: one count
    delayMicroseconds(200);
    digitalWrite(CLK, HIGH);
    delayMicroseconds(200);
  }
  total += 40;
  Serial.print("pulses="); Serial.print(total);
  Serial.print("  Q1="); Serial.print(digitalRead(Q1_PIN));
  Serial.print(" (bit0="); Serial.print(total & 1);
  Serial.print(")  Q4="); Serial.print(digitalRead(Q4_PIN));
  Serial.print(" (bit3="); Serial.print((total >> 3) & 1);
  Serial.println(")");
  delay(1000);
}
