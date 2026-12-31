// Read the DFR0075 analog keypad on A0 and print the raw count when it changes.
// The wiki gives no key table, so press each key and note its count for your own table.
int lastRaw = -1;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  if (abs(raw - lastRaw) > 5) {
    Serial.print("raw ");
    Serial.println(raw);
    lastRaw = raw;
  }
  delay(50);
}
