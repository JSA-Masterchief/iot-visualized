// List the files on a microSD card through the built-in SD library.
// Wiring: 5v -> 5V, GND -> GND, CLK -> D13, DO -> D12, DI -> D11, CS -> D10.
// The breakout has a 5 V to 3 V regulator and 3 V level shifting, so a 5 V Uno works with it.
#include <SPI.h>
#include <SD.h>

const int CS_PIN = 10;

void printDirectory(File dir, int depth) {
  while (true) {
    File entry = dir.openNextFile();
    if (!entry) break;
    for (int i = 0; i < depth; i++) Serial.print("  ");
    Serial.print(entry.name());
    if (entry.isDirectory()) {
      Serial.println("/");
      printDirectory(entry, depth + 1);
    } else {
      Serial.print("  ");
      Serial.println(entry.size());
    }
    entry.close();
  }
}

void setup() {
  Serial.begin(9600);
  if (!SD.begin(CS_PIN)) {
    Serial.println("card not found: check the wiring, the card and the CS pin");
    return;
  }
  Serial.println("card OK, files:");
  File root = SD.open("/");
  printDirectory(root, 0);
  root.close();
}

void loop() {
}
