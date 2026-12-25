// TL7705A reset watch: read RESET (pin 6, active low) on D2 and print each change.
// Low means the supply is below the 4.55 V threshold (or the reset delay is still running).
int last = -1;

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT_PULLUP);
}

void loop() {
  int r = digitalRead(2);
  if (r != last) {
    last = r;
    if (r == HIGH) {
      Serial.println("RESET high: supply OK");
    } else {
      Serial.println("RESET low: supply below threshold");
    }
  }
  delay(10);
}
