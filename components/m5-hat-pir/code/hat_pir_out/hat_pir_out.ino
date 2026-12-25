// Prints the PIR HAT's OUT line on GPIO 13 each time it changes.
// Board: any ESP32 with the esp32:esp32:esp32 core. Wiring: OUT -> GPIO 13, plus 3V3 and GND.
// The docs give a 2 second delay after a detection. They do not say which level means motion,
// so compare the printed level with the room when you test it.
const int PIR_OUT = 13;
int last = -1;

void setup() {
  pinMode(PIR_OUT, INPUT);
  Serial.begin(115200);
  Serial.println("Waiting for the PIR HAT to settle (about 60 seconds)");
  delay(60000);
}

void loop() {
  int now = digitalRead(PIR_OUT);
  if (now != last) {
    Serial.println(now == HIGH ? "OUT HIGH" : "OUT LOW");
    last = now;
  }
  delay(50);
}
