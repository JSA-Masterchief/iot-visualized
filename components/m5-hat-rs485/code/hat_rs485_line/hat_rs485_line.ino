// Hat RS485: sends a line and echoes what it hears over UART at 115200 baud.
// Hat on an M5StickC (ESP32). The pins below are the Hat-Bus names from the docs; the GPIO numbers are set by the
// defines, so check them against the M5StickC pin table on the docs before you wire anything.
#define RX_PIN 36   // set to the StickC pin wired to UART_RX
#define TX_PIN 26   // set to the StickC pin wired to UART_TX

HardwareSerial rs(1);

void setup() {
  Serial.begin(115200);
  rs.begin(115200, SERIAL_8N1, RX_PIN, TX_PIN);
}

void loop() {
  rs.print("hello\r\n");
  while (rs.available()) Serial.write(rs.read());
  delay(1000);
}
