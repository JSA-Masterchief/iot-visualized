// ESP-01S (ESP8266 Wi-Fi module, 2 x 4 header): blink an LED on GPIO2 (module pad 2) and print chip info. 3.3 V part: power it from 3.3 V,
// not from the Uno's 5 V. LED with a 330 ohm resistor from GPIO2 to GND. Board: Generic ESP8266 Module.
const int LED_PIN = 2;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  Serial.printf("\nChip ID %06X, flash %u bytes\n", ESP.getChipId(), ESP.getFlashChipRealSize());
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
}
