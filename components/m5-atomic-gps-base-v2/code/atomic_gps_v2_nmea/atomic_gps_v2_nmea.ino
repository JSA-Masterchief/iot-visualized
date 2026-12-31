// Atomic GPS Base v2.0: prints the NMEA sentences the GNSS module sends on its UART.
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
// Set RX_PIN and TX_PIN to the Atom host's UART pins for UART_RX and UART_TX (docs host table).
// 115200 baud is the rate used here; the docs' Arduino example is the reference for the rate.
#define RX_PIN 21
#define TX_PIN 22

HardwareSerial gps(1);

void setup() {
  Serial.begin(115200);
  gps.begin(115200, SERIAL_8N1, RX_PIN, TX_PIN);
}

void loop() {
  while (gps.available()) {
    Serial.write(gps.read());
  }
}
