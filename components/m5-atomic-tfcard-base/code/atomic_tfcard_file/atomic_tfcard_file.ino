// Atomic TFCard Base: writes a text file to the card and reads it back (SD library on the host).
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
// Library: SD (the ESP32 core includes it). Set CS_PIN to the host pin wired to the base's card chip select.
// The docs' bus has MOSI, CLK and MISO on positions 5, 7 and 9; the chip select is not one of the bus pins, so set it.
#include <SPI.h>
#include <SD.h>

#define CS_PIN 4

void setup() {
  Serial.begin(115200);
  if (!SD.begin(CS_PIN)) {
    Serial.println("No card found: check the slot and FAT/FAT32 format.");
    return;
  }
  File f = SD.open("/test.txt", FILE_WRITE);
  if (f) {
    f.println("hello from the Atomic TFCard Base");
    f.close();
  }
  f = SD.open("/test.txt");
  while (f && f.available()) Serial.write(f.read());
  if (f) f.close();
}

void loop() {}
