// Hat 18650C: a battery Hat needs no code. This sketch only shows the StickC running from it.
// Hat on an M5StickC (ESP32). The pins below are the Hat-Bus names from the docs; the GPIO numbers are set by the
// defines, so check them against the M5StickC pin table on the docs before you wire anything.
void setup() {
  Serial.begin(115200);
  Serial.println("Hat 18650C: powered from the battery; no code needed for the Hat itself.");
}

void loop() {
  delay(5000);
}
