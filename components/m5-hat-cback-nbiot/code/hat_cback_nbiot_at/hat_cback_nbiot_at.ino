// Hat CBack NBIoT: sends AT and prints the module's reply over UART at 115200 bps.
// Hat on an M5StickC (ESP32). The pins below are the Hat-Bus names from the docs; the GPIO numbers are set by the
// defines, so check them against the M5StickC pin table on the docs before you wire anything.
#define RX_PIN 36   // set to the StickC pin wired to UART_RX (docs: check the StickC pin table)
#define TX_PIN 26   // set to the StickC pin wired to UART_TX

HardwareSerial nb(1);

void setup() {
  Serial.begin(115200);
  nb.begin(115200, SERIAL_8N1, RX_PIN, TX_PIN);
  delay(1000);
  nb.print("AT\r\n");
}

void loop() {
  while (nb.available()) Serial.write(nb.read());
  delay(2000);
  nb.print("AT\r\n");
}
