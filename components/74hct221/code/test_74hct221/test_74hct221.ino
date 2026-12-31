// 74HCT221 one-shot
// One retriggerable one-shot (section 1). 1A (pin 1, active-LOW trigger) is driven from D2 and idles HIGH.
// 1Q (pin 13) is read on D3. 1B (pin 2) and 1RN (pin 3) are tied HIGH; 2AN, 2B and 2RN are tied so section 2 stays idle.
// External timing (not on the board model): R = 100 kOhm from pin 15 (1RCX) to 5 V, C = 10 uF between pin 14 (1CX) and pin 15.
// Measures the HIGH pulse that one falling edge makes.
// A falling edge on D2 starts the pulse. The sketch measures how long Q stays HIGH; the length depends on the R and C you fit.
const int TRIG_PIN = 2;
const int Q_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  digitalWrite(TRIG_PIN, HIGH);
  pinMode(Q_PIN, INPUT);
}

void loop() {
  digitalWrite(TRIG_PIN, LOW);     // falling edge triggers the one-shot
  delay(1);
  digitalWrite(TRIG_PIN, HIGH);
  unsigned long start = millis();
  while (digitalRead(Q_PIN) == LOW && millis() - start < 2000) {}   // wait for Q to go HIGH
  unsigned long high_start = millis();
  while (digitalRead(Q_PIN) == HIGH && millis() - high_start < 30000) {}   // time the HIGH pulse
  Serial.print("pulse length ms: ");
  Serial.println(millis() - high_start);
  delay(2000);
}
