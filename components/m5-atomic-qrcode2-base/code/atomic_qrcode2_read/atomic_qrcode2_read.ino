// Atomic QRCode2 Base: prints each code the scanner reads, from its UART at 115200 baud.
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
// Set RX_PIN and TX_PIN to the Atom host's UART pins for UART_RX and UART_TX (docs host table).
// TRIG_PIN: the host pin wired to TRIG on the bus. Pull it high while idle.
#define RX_PIN 21
#define TX_PIN 22
#define TRIG_PIN 23

HardwareSerial scanner(1);

void setup() {
  Serial.begin(115200);
  scanner.begin(115200, SERIAL_8N1, RX_PIN, TX_PIN);
  pinMode(TRIG_PIN, OUTPUT);
  digitalWrite(TRIG_PIN, HIGH);
}

void loop() {
  while (scanner.available()) {
    Serial.write(scanner.read());
  }
}
