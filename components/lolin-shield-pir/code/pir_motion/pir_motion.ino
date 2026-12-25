// Print a message when the PIR output changes. The shield's default output pin is D3 (GPIO0) (page).
// The output is HIGH while motion is detected. The page gives no timing for it.

bool lastState = false;

void setup() {
  Serial.begin(115200);
  pinMode(D3, INPUT);
}

void loop() {
  bool motion = digitalRead(D3) == HIGH;
  if (motion != lastState) {
    lastState = motion;
    Serial.println(motion ? "Motion" : "Quiet");
  }
  delay(50);
}
