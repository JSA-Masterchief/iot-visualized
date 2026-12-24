// CD4033B: clock it from D2, reset from D3, and watch the carry line (pin 5) on D4. Ripple blanking is left
// tied HIGH (no blanking). Wiring: CLK (1) <- D2, RST (15) <- D3, COUT (5) -> D4, INH (2) -> GND,
//         RBI (3) -> 5V, LT (14) -> 5V, VDD (16) -> 5V, VSS (8) -> GND. Segment outputs are left open here.

const int CLK = 2, RST = 3, COUT = 4;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  pinMode(COUT, INPUT);
  digitalWrite(CLK, LOW);
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RST, HIGH);
  delay(2);
  digitalWrite(RST, LOW);
  delay(2);
  for (int i = 1; i <= 22; i++) {
    digitalWrite(CLK, HIGH);
    delay(5);
    digitalWrite(CLK, LOW);
    delay(5);
    Serial.print("pulse ");
    Serial.print(i);
    Serial.print(" carry=");
    Serial.println(digitalRead(COUT));
  }
  Serial.println("--- reset ---");
  delay(2000);
}
