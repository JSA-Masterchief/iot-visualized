// Prints the button state on the Serial Monitor.
// Board: M5Stack ATOM Lite (esp32:esp32:m5stack_atom). The button is on G39 (docs).
const int BUTTON = 39;

void setup() {
  pinMode(BUTTON, INPUT);
  Serial.begin(115200);
}

void loop() {
  Serial.println(digitalRead(BUTTON) == HIGH ? "level HIGH" : "level LOW");
  delay(200);
}
