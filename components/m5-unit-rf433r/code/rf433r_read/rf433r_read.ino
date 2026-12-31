// Unit RF433R: the demodulated ASK data is on the Grove white wire (RF_RX).
// Wiring: Grove black to GND, red to 5V, white (RF_RX) to D2. The yellow wire is NC.
const int RX_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(RX_PIN, INPUT);
}

void loop() {
  static int last = -1;
  int level = digitalRead(RX_PIN);
  if (level != last) {
    Serial.println(level ? "1" : "0");
    last = level;
  }
}
