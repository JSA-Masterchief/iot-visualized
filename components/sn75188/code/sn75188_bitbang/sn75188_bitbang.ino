// SN75188 quad line driver: send a text line as RS-232 level serial.
// Bit-bang one line at 9600 baud, 8N1, idle HIGH, out of driver 1.
// Wiring (outside this model): D2 -> 1A. VCC+ and VCC- rails on the chip, GND shared with the Uno.
// Driver 1 is an inverter, so a HIGH 1A (idle) gives a negative RS-232 level (mark), as UART idle requires.

const int TX_PIN = 2;
const unsigned long BIT_US = 104;  // one bit at 9600 baud (about 104 microseconds)

void sendByte(uint8_t b) {
  digitalWrite(TX_PIN, LOW);             // start bit
  delayMicroseconds(BIT_US);
  for (int i = 0; i < 8; i++) {          // data bits, least significant first
    digitalWrite(TX_PIN, (b >> i) & 1);
    delayMicroseconds(BIT_US);
  }
  digitalWrite(TX_PIN, HIGH);            // stop bit
  delayMicroseconds(BIT_US);
}

void setup() {
  pinMode(TX_PIN, OUTPUT);
  digitalWrite(TX_PIN, HIGH);            // idle
}

void loop() {
  const char *msg = "HELLO";
  for (int i = 0; msg[i] != 0; i++) {
    sendByte(msg[i]);
  }
  sendByte('\r');
  sendByte('\n');
  delay(1000);
}
