// Print the state of the boot button on GPIO0 twice a second. The boot button pulls GPIO0 low when pressed.
// No library is needed.

void setup() {
  Serial.begin(115200);
  pinMode(0, INPUT_PULLUP);
}

void loop() {
  Serial.println(digitalRead(0) == LOW ? "boot button pressed" : "boot button released");
  delay(500);
}
