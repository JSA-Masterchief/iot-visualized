// Prints the button level on the Serial Monitor.
// Board: M5Stack AtomS3 Lite. The button is on G41 (docs PinMap).
// There is no separate Arduino entry for the Lite: esp32:esp32:m5stack_atoms3 is the nearest profile.
const int BUTTON = 41;

void setup() {
  pinMode(BUTTON, INPUT);
  Serial.begin(115200);
}

void loop() {
  Serial.println(digitalRead(BUTTON) == HIGH ? "level HIGH" : "level LOW");
  delay(200);
}
