// CD4521B 24-stage ripple counter. IN1 (count input, falls) on D2. RESET on D4 (HIGH clears).
// Q18 read on D3. IN2 tied LOW. The sketch counts 262,143 falling edges, reads Q18 (expect LOW),
// then counts one more edge and reads Q18 again (expect HIGH, since 2^18 = 262,144).

const int CLK_PIN = 2;
const int Q18_PIN = 3;
const int RST_PIN = 4;

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, HIGH);
  pinMode(RST_PIN, OUTPUT);
  pinMode(Q18_PIN, INPUT);
  Serial.begin(9600);

  digitalWrite(RST_PIN, HIGH);   // reset to all zeros
  delay(2);
  digitalWrite(RST_PIN, LOW);
  delay(2);

  Serial.println("counting 262143 falling edges");
  for (long i = 0; i < 262143L; i++) {
    digitalWrite(CLK_PIN, LOW);   // falling edge
    digitalWrite(CLK_PIN, HIGH);
  }
  delay(10);
  Serial.print("after 262143 edges, Q18 = ");
  Serial.println(digitalRead(Q18_PIN));

  digitalWrite(CLK_PIN, LOW);
  digitalWrite(CLK_PIN, HIGH);
  delay(10);
  Serial.print("after 262144 edges, Q18 = ");
  Serial.println(digitalRead(Q18_PIN));
}

void loop() {}
