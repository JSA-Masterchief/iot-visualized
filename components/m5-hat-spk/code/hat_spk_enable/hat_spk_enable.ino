// Hat SPK: sets the SD pin high to enable the PAM8303 (the docs' test program is the reference).
// Hat on an M5StickC (ESP32). The pins below are the Hat-Bus names from the docs; the GPIO numbers are set by the
// defines, so check them against the M5StickC pin table on the docs before you wire anything.
#define SD_PIN 26   // set to the StickC pin wired to SD

void setup() {
  pinMode(SD_PIN, OUTPUT);
  digitalWrite(SD_PIN, HIGH);   // enable the amplifier; the audio input IN- needs a source from your sketch or a module
}

void loop() {
  delay(1000);
}
