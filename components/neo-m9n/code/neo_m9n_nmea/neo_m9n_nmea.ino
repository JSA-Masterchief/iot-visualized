// u-blox NEO-M9N-00B (GNSS receiver module): print the NMEA sentences the GNSS receiver sends on its UART. 3.3 V part: use a 3.3 V board (ESP32 here).
// Wiring: module TXD to ESP32 GPIO16 (RX2), module RXD to GPIO17 (TX2), VCC and V_IO to 3.3 V, GND to GND, an active GNSS antenna on RF_IN.
// The default baud rate is 9600 (datasheet default). Outdoors with a clear sky, a first fix can take minutes.
HardwareSerial gnss(2);

void setup() {
  Serial.begin(115200);
  gnss.begin(9600, SERIAL_8N1, 16, 17);
}

void loop() {
  while (gnss.available()) {
    Serial.write(gnss.read());
  }
}
