// 74HC594: shift a byte in on SER, then pulse RCLK to copy it to the outputs. Read QA.
// Wiring: SER (pin 14) -> D2, SRCLK (pin 11) -> D3, RCLK (pin 12) -> D4, QA (pin 15) -> D5,
// SRCLR (pin 10) and RCLR (pin 13) -> 5V (no clear), VCC (pin 16) -> 5V, GND (pin 8) -> GND.

void pulse(int pin) {
  digitalWrite(pin, LOW);
  delayMicroseconds(10);
  digitalWrite(pin, HIGH);
  delayMicroseconds(10);
}

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  digitalWrite(3, LOW);
  digitalWrite(4, LOW);
}

void loop() {
  const int byteOut = 0b10100110;
  for (int i = 7; i >= 0; i--) {
    digitalWrite(2, (byteOut >> i) & 1);   // MSB first
    pulse(3);                               // SRCLK: shift
  }
  pulse(4);                                 // RCLK: copy to the outputs
  Serial.print("sent 10100110, QA now = ");
  Serial.println(digitalRead(5));
  delay(2000);
}
