// Press-to-water pump on a SparkFun Thing Plus ESP32.
// Pump switch (IRLML2502 gate) on A1 (GPIO25) through 100 Ohm.
// Button on GPIO27 (to GND). Run LED on GPIO14.

const int PUMP_PIN = 25;
const int BTN_PIN = 27;
const int LED_PIN = 14;
const unsigned long MAX_RUN_MS = 30000;   // safety stop

bool pumping = false;
bool lastBtn = HIGH;
unsigned long startedAt = 0;

void setPump(bool on) {
  pumping = on;
  digitalWrite(PUMP_PIN, on ? HIGH : LOW);
  digitalWrite(LED_PIN, on ? HIGH : LOW);
  if (on) startedAt = millis();
  Serial.println(on ? "Pump on" : "Pump off");
}

void setup() {
  Serial.begin(115200);
  pinMode(PUMP_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BTN_PIN, INPUT_PULLUP);
  setPump(false);
}

void loop() {
  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) {
    delay(30);
    setPump(!pumping);
  }
  lastBtn = b;

  if (pumping && millis() - startedAt >= MAX_RUN_MS) {
    Serial.println("Safety stop after 30 s");
    setPump(false);
  }
  delay(10);
}
