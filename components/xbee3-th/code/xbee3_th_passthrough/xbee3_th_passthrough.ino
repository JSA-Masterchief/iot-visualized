// XBee 3 through-hole: AT-command pass-through. 3.3 V part (2.1 V to 3.6 V): use a 3.3 V board (ESP32 here), not a 5 V Uno.
// Wiring: XBee DOUT (pin 2) to ESP32 GPIO16 (RX2), XBee DIN (pin 3) to GPIO17 (TX2), VCC (pin 1) to 3V3, GND (pin 10) to GND.
// Open the Serial Monitor at 115200 with "No line ending", type +++ and wait for OK, then type AT commands such as ATID or ATVR.
HardwareSerial xbee(2);

void setup() {
  Serial.begin(115200);
  xbee.begin(9600, SERIAL_8N1, 16, 17);   // XBee default baud rate is 9600
}

void loop() {
  while (Serial.available()) xbee.write(Serial.read());
  while (xbee.available()) Serial.write(xbee.read());
}
