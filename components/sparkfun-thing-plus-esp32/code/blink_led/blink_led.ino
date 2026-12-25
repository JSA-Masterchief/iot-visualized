// Blink the blue LED on GPIO 13 once a second and print the state on the serial monitor.
// Board: SparkFun ESP32 Thing Plus (WRL-15663). Choose it under Tools > Board. Serial monitor at 115200 baud.
// The LED is on GPIO 13 (pinout picture, and the hookup guide's Blink example). No wiring is needed.

const int LED_PIN = 13;

void setup() {
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  Serial.println("LED on");
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  Serial.println("LED off");
  delay(1000);
}
