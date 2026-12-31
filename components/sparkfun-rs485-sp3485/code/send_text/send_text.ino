// SparkFun RS-485 breakout (SP3485): send a line of text on the A/B pair, no library.
// Wiring: 3-5V -> 3V3, GND -> GND, RX-I -> D3 (this sketch's TX), TX-O -> D2 (this sketch's RX), RTS -> D4.
// RX-I feeds the chip's driver input (DI) and TX-O is its receiver output (RO). RTS drives DE and /RE together:
// high = transmit, low = receive.

#include <SoftwareSerial.h>

SoftwareSerial rs485(2, 3);       // RX = D2 (from TX-O), TX = D3 (to RX-I)
const int RTS = 4;

void setup() {
  pinMode(RTS, OUTPUT);
  digitalWrite(RTS, LOW);         // listen by default
  rs485.begin(9600);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RTS, HIGH);        // transmit
  rs485.println("hello from the Uno");
  rs485.flush();                  // wait until the last bit has left
  digitalWrite(RTS, LOW);         // back to listening
  unsigned long t = millis();
  while (millis() - t < 1000) {
    if (rs485.available()) Serial.write(rs485.read());
  }
}
