// E22-900M30S: reset the SX1262 and watch its BUSY pin. 3.3 V logic: use a 3.3 V board (ESP32 here), not a 5 V Uno.
// Wiring (ESP32): NRST to GPIO4, BUSY to GPIO5, VCC and GND to the supply (see the pin notes), antenna on ANT.
// After a reset the radio holds BUSY high while it starts, then BUSY goes low and it can take SPI commands.
const int NRST_PIN = 4;
const int BUSY_PIN = 5;

void setup() {
  Serial.begin(115200);
  pinMode(NRST_PIN, OUTPUT);
  pinMode(BUSY_PIN, INPUT);
  digitalWrite(NRST_PIN, LOW);
  delay(10);
  digitalWrite(NRST_PIN, HIGH);
  unsigned long t0 = millis();
  while (digitalRead(BUSY_PIN) == HIGH && millis() - t0 < 1000) {
    delay(1);
  }
  Serial.print("BUSY went low after ");
  Serial.print(millis() - t0);
  Serial.println(" ms");
}

void loop() {
  Serial.print("BUSY = ");
  Serial.println(digitalRead(BUSY_PIN));
  delay(1000);
}
