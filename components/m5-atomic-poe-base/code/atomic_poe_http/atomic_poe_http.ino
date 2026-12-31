// Atomic PoE Base: the W5500 needs the host's SPI pins. This sketch shows the library call sequence.
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
// Library: Ethernet.h with the W5500 driver (the docs' PoE example uses the W5500 library).
// Set CS_PIN to the Atom host's pin for CS (docs host table). SCK, MISO and MOSI use the host's SPI pins.
#include <SPI.h>
#include <Ethernet.h>

#define CS_PIN 21

EthernetServer server(80);

void setup() {
  Serial.begin(115200);
  Ethernet.init(CS_PIN);
  byte mac[] = {0xDE, 0xAD, 0xBE, 0xEF, 0x00, 0x01};
  Ethernet.begin(mac);
  server.begin();
  Serial.println(Ethernet.localIP());
}

void loop() {
  EthernetClient client = server.available();
  if (client) {
    client.println("HTTP/1.1 200 OK");
    client.println("Content-Type: text/plain");
    client.println();
    client.println("hello from the Atomic PoE Base");
    client.stop();
  }
}
