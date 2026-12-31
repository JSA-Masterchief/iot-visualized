// Atomic GPS Base (v1): prints the NMEA sentences from the M8030-KT on its UART at 9600 baud (docs).
// RX_PIN is the host pin that receives the base's UART_TX line. Set it from the docs' host table.
// The ESP32 default is used here; change it if the host table says otherwise.
#define RX_PIN 21
#define TX_PIN 22

HardwareSerial gps(1);

void setup() {
  Serial.begin(115200);
  gps.begin(9600, SERIAL_8N1, RX_PIN, TX_PIN);
}

void loop() {
  while (gps.available()) {
    Serial.write(gps.read());
  }
}
