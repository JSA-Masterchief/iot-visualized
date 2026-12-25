// CD74AC323: 8-bit universal shift register, shift right
// Shift right: S0 HIGH, S1 LOW. Serial data DS0 (pin 11) on D3, clock CP (pin 12) on D2, output Q7 (pin 17) read on D4.
// MR (pin 9) is tied HIGH (no reset). OE1 and OE2 are tied HIGH, so the I/O pins are disabled.
// Eight zeros clear the register. A single 1 entered on the first clock reaches Q7 after seven more clocks.
// On the 323, MR would clear on the clock edge (synchronous); it is not used here.
const int CP_PIN = 2;
const int DS0_PIN = 3;
const int Q7_PIN = 4;

void clockOnce() {
  digitalWrite(CP_PIN, HIGH);
  delay(5);
  digitalWrite(CP_PIN, LOW);
  delay(5);
}

void setup() {
  pinMode(CP_PIN, OUTPUT);
  pinMode(DS0_PIN, OUTPUT);
  pinMode(Q7_PIN, INPUT);
  digitalWrite(CP_PIN, LOW);
  digitalWrite(DS0_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(DS0_PIN, LOW);
  for (int i = 0; i < 8; i++) {
    clockOnce();
  }

  digitalWrite(DS0_PIN, HIGH);
  clockOnce();
  digitalWrite(DS0_PIN, LOW);

  for (int n = 1; n <= 7; n++) {
    clockOnce();
    int q7 = digitalRead(Q7_PIN);
    int expect = (n == 7) ? 1 : 0;
    Serial.print("clocks after the 1: ");
    Serial.print(n);
    Serial.print("  Q7=");
    Serial.print(q7);
    Serial.println(q7 == expect ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
