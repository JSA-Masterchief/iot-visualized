// Atomic RS485 Base: sends a frame and reads the reply on the RS-485 bus.
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
// Set RX_PIN and TX_PIN to the Atom host's pins for RS485_RX and RS485_TX (docs host table).
#define RX_PIN 21
#define TX_PIN 22

HardwareSerial rs(1);

void setup() {
  Serial.begin(115200);
  rs.begin(9600, SERIAL_8N1, RX_PIN, TX_PIN);
}

void loop() {
  rs.print("ping\r\n");
  delay(500);
  while (rs.available()) Serial.write(rs.read());
  delay(1000);
}
