// RS-485 half duplex with an SN75176B on the hardware serial port.
// Wiring: D -> TX (D1), R -> RX (D0), DE and RE tied together -> D2, VCC -> 5V, GND -> GND, A/B -> the bus
// (Disconnect D0/D1 while uploading.)

const int DIR = 2;                 // high = transmit, low = receive

void setup() {
  pinMode(DIR, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(DIR, HIGH);
  Serial.println("hello bus");
  Serial.flush();                  // wait until the last byte has left
  digitalWrite(DIR, LOW);
  delay(1000);
}
