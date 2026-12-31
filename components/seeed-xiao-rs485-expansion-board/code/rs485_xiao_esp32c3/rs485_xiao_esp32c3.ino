// Receive and echo bytes on the Seeed XIAO RS-485 expansion board (XIAO ESP32-C3).
// The wiki's example: Serial1.begin(9600, SERIAL_8N1, D5, D4): D5 is RX, D4 is TX. D2 is the direction pin.
// D2 LOW = receive mode. The wiki says the sketch does not need to drive DE when hardware auto-direction is used.
const int DE_PIN = D2;

void setup() {
  Serial.begin(115200);
  pinMode(DE_PIN, OUTPUT);
  digitalWrite(DE_PIN, LOW);            // receive mode
  Serial1.begin(9600, SERIAL_8N1, D5, D4);
  Serial.println("RS-485 receive at 9600 baud.");
}

void loop() {
  while (Serial1.available()) {
    char c = Serial1.read();
    Serial.write(c);
  }
}
