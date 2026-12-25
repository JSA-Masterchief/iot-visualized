// Receives bytes from the RS485 bus through Unit RS485 and echoes them as hex; sends "hello" every 2 s.
// Needs a separate 12 V supply on the unit's 12V+ and 12V- terminal. The Grove 5V pin is the unit's own output, not an input.
// Wiring: Grove yellow (UART_RX, the unit's data out) -> D10, Grove white (UART_TX, the unit's data in) -> D11,
// plus GND. The unit switches its driver direction automatically, so no direction pin is needed.
// The docs give no baud rate for this unit. 9600 is used here and must match every other device on the bus.
#include <SoftwareSerial.h>
SoftwareSerial rs485(10, 11);  // RX on D10, TX on D11

unsigned long lastSend = 0;

void setup() {
  Serial.begin(9600);
  rs485.begin(9600);
  Serial.println("RS485 bridge at 9600 baud");
}

void loop() {
  while (rs485.available()) {
    byte b = rs485.read();
    if (b < 16) Serial.print("0");
    Serial.print(b, HEX);
    Serial.print(" ");
  }
  if (millis() - lastSend > 2000) {
    rs485.print("hello\n");
    lastSend = millis();
  }
}
