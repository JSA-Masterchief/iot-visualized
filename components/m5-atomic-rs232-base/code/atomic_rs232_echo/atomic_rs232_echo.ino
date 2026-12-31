// Atomic RS232 Base: passes UART data between the Atom and the RS-232 device.
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
// Set RX_PIN and TX_PIN to the Atom host's UART pins (docs host table). 9600 baud is an example rate.
#define RX_PIN 21
#define TX_PIN 22

HardwareSerial rs(1);

void setup() {
  Serial.begin(115200);
  rs.begin(9600, SERIAL_8N1, RX_PIN, TX_PIN);
}

void loop() {
  while (rs.available()) Serial.write(rs.read());
  while (Serial.available()) rs.write(Serial.read());
}
