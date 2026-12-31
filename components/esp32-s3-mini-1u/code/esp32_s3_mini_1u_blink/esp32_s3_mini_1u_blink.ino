// ESP32-S3-MINI-1U (small Wi-Fi + Bluetooth LE module, antenna connector): blink an LED on the module's IO4 (module pin 8) and print the chip info.
// Wire an LED with a 330 ohm resistor from IO4 to GND. The module is a 3.3 V part: power it from a 3.3 V supply
// (or a dev board), never from 5 V.
const int LED_PIN = 4;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  Serial.printf("%s, revision %d, %d core(s), %u MHz\n", ESP.getChipModel(), ESP.getChipRevision(), ESP.getChipCores(), ESP.getCpuFreqMHz());
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
}
