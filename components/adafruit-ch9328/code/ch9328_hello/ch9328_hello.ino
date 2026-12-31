// Type "Hello from the CH9328" on the host computer through the CH9328 UART to HID keyboard board, from an ESP32.
// Wiring: ESP32 GPIO 17 (TX) -> board RX, ESP32 GND -> board GND. The board is powered from its own USB-C port.
// Set the mode switches (2, 3, 4 all ON = mode 0, plain ASCII) before plugging the board in. The CH9328 reads 9600 baud serial.

void setup() {
  Serial1.begin(9600, SERIAL_8N1, -1, 17);   // TX only on GPIO 17
  delay(3000);                               // let the host enumerate the keyboard
  Serial1.println("Hello from the CH9328");
}

void loop() {
}
