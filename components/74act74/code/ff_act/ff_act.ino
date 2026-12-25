// SN74ACT74 dual D flip-flop, channel 1
// Channel 1 only: D on D2, clock on D3, Q on D4. Clear and preset are tied high (inactive); channel 2 is tied off.
// Each step sets D, gives one rising clock edge, and reads Q.
const int D_PIN = 2;
const int CLK_PIN = 3;
const int Q_PIN = 4;

void setup() {
  pinMode(D_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  int pattern[6] = {1, 0, 0, 1, 1, 0};
  for (int i = 0; i < 6; i++) {
    digitalWrite(D_PIN, pattern[i]);
    delay(2);
    digitalWrite(CLK_PIN, HIGH);   // rising edge captures D
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
    Serial.print("D=");
    Serial.print(pattern[i]);
    Serial.print("  Q after clock=");
    Serial.println(digitalRead(Q_PIN));
  }
  Serial.println("---");
  delay(3000);
}
