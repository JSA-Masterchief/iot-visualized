// CD4022B octal Johnson counter. CLOCK on D2, RESET on D3, CLOCK INHIBIT tied low.
// Decoded outputs 0..3 on A0..A3 (pins 2, 1, 3, 7). CARRY OUT on D10.
// Test: reset, then 12 clock pulses. Print which of decoded 0..3 is HIGH after each pulse.

const int CLK_PIN = 2;
const int RST_PIN = 3;
const int CO_PIN = 10;
const int D_PIN[4] = {A0, A1, A2, A3};   // decoded 0, 1, 2, 3

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(RST_PIN, OUTPUT);
  pinMode(CO_PIN, INPUT);
  for (int i = 0; i < 4; i++) pinMode(D_PIN[i], INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RST_PIN, HIGH);
  delay(2);
  digitalWrite(RST_PIN, LOW);
  delay(2);

  for (int pulse = 1; pulse <= 12; pulse++) {
    digitalWrite(CLK_PIN, HIGH);
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print("  decoded 0..3 high: ");
    int found = -1;
    for (int i = 0; i < 4; i++) {
      if (digitalRead(D_PIN[i])) found = i;
    }
    if (found < 0) Serial.print("none (count 4..7)");
    else Serial.print(found);
    Serial.print("  carry=");
    Serial.println(digitalRead(CO_PIN));
  }
  delay(3000);
}
