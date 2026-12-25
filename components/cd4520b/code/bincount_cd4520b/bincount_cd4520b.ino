// CD4520B counter A. CLOCK A on D2, ENABLE A (pin 2) tied HIGH, RESET A on D3, outputs Q1A..Q4A on A0..A3.
// Counter B is not used: its clock, enable and reset are tied low.
// Test: reset, then 20 clock pulses. The count should read 0..15 then wrap to 0..3.

const int CLK_PIN = 2;
const int RST_PIN = 3;
const int Q_PIN[4] = {A0, A1, A2, A3};   // bit 0 .. bit 3

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) value |= digitalRead(Q_PIN[i]) << i;
  return value;
}

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(RST_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RST_PIN, HIGH);   // reset
  delay(2);
  digitalWrite(RST_PIN, LOW);

  for (int pulse = 1; pulse <= 20; pulse++) {
    digitalWrite(CLK_PIN, HIGH); // rising edge: one count
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print(" count ");
    Serial.println(readCount());
  }
  delay(3000);
}
