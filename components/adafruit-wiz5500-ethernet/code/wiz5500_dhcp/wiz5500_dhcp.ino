// Get an IP address over DHCP through the Wiz5500 breakout and print it. Uses the Ethernet library that ships with the IDE.
// Wiring: VIN -> 5V, GND -> GND, SCK -> D13, MISO -> D12, MOSI -> D11, CS -> D10, RST -> D9. Plug in an Ethernet cable.

#include <SPI.h>
#include <Ethernet.h>

const int PIN_RST = 9;
byte mac[] = {0xDE, 0xAD, 0xBE, 0xEF, 0xFE, 0xED};

void setup() {
  Serial.begin(9600);
  pinMode(PIN_RST, OUTPUT);
  digitalWrite(PIN_RST, LOW);          // hold reset low for at least 500 us
  delay(2);
  digitalWrite(PIN_RST, HIGH);
  delay(500);
  Ethernet.init(10);                   // CS on D10
  if (Ethernet.begin(mac) == 0) {
    Serial.println("DHCP failed: check the cable");
  } else {
    Serial.print("IP address: ");
    Serial.println(Ethernet.localIP());
  }
}

void loop() {
}
