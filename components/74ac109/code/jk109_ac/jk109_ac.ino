// CD74AC109 / CD74ACT109: dual JK flip-flop, toggle mode on flip-flop 1
// Flip-flop 1 is a toggle flip-flop: J (pin 2) tied HIGH, K-bar (pin 3) tied LOW (so K is active), clear and preset
// tied HIGH (inactive). CLK (pin 4) on D2, output 1Q (pin 6) read on D3.
// Each falling edge of CLK toggles 1Q. The sketch makes CLK edges and prints the output.
const int CLK_PIN = 2;
const int Q_PIN = 3;

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, HIGH);
  Serial.begin(9600);
}

void loop() {
  int last = digitalRead(Q_PIN);
  for (int n = 0; n < 4; n++) {
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
    int q = digitalRead(Q_PIN);
    Serial.print("clock edge ");
    Serial.print(n);
    Serial.print("  1Q=");
    Serial.println(q);
    last = q;
  }
  Serial.println("---");
  delay(2000);
}
