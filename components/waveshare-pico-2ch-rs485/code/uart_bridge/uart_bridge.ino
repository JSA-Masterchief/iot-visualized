// Bridge the two UART channels of the Pico-2CH-RS485 module: channel 0 on GP0 (TX) and GP1 (RX), channel 1 on
// GP4 (TX) and GP5 (RX). Bytes arriving on one channel go out on the other. The wiki's pin table lists no
// direction-control pin for the RS485 transceiver, so this sketch does not switch driver direction: check the
// wiki's demo before using it on a real bus. No library is used.

void setup() {
  Serial.begin(115200);
  Serial1.setTX(0);
  Serial1.setRX(1);
  Serial1.begin(115200);
  Serial2.setTX(4);
  Serial2.setRX(5);
  Serial2.begin(115200);
  Serial.println("Bridging GP0/GP1 with GP4/GP5 at 115200 baud");
}

void loop() {
  while (Serial1.available() > 0) {
    Serial2.write(Serial1.read());
  }
  while (Serial2.available() > 0) {
    Serial1.write(Serial2.read());
  }
}
