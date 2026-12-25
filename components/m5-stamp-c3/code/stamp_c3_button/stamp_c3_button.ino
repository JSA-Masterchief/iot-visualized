// Reads the onboard button on G3 and prints the level.
// Board: M5Stamp C3 (esp32:esp32:m5stack_stamp_c3). G3 is the programmable button and is not on the pads.
const int BUTTON = 3;

void setup() {
  pinMode(BUTTON, INPUT_PULLUP);
  Serial.begin(115200);
}

void loop() {
  Serial.println(digitalRead(BUTTON) == HIGH ? "level HIGH" : "level LOW");
  delay(200);
}
