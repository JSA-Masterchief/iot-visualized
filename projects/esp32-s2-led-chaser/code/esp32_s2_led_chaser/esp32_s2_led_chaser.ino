// LED chaser on an ESP32-S2: three LEDs on GPIO1, GPIO2 and GPIO3 light one after another.
// Wiring: each LED anode to its pin through 220 Ohm; all cathodes to GND.
const int LED_PINS[3] = {1, 2, 3};
const int STEP_MS = 250;

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 3; i++) {
    pinMode(LED_PINS[i], OUTPUT);
    digitalWrite(LED_PINS[i], LOW);
  }
}

void loop() {
  for (int i = 0; i < 3; i++) {
    for (int j = 0; j < 3; j++) {
      digitalWrite(LED_PINS[j], j == i ? HIGH : LOW);
    }
    Serial.print("LED ");
    Serial.println(i + 1);
    delay(STEP_MS);
  }
}
