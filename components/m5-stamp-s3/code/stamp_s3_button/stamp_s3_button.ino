// Reads the button on G0 and prints the level.
// Board: M5Stamp S3 (esp32:esp32:m5stack_stamp_s3). G0 is the programmable button and boot pin (docs).
const int BUTTON = 0;

void setup() {
  pinMode(BUTTON, INPUT_PULLUP);
  Serial.begin(115200);
}

void loop() {
  Serial.println(digitalRead(BUTTON) == HIGH ? "level HIGH" : "level LOW");
  delay(200);
}
