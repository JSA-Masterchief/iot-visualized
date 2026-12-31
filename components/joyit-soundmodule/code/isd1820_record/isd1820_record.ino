// Record and play back with the SBC-SoundModule (ISD1820). The module runs at 3.3 V, so use a 3.3 V board
// (for example an ESP32) and its 3.3 V logic. Pin numbers below are an example for an ESP32 dev board.
// REC is active HIGH and wins over the play pins (Joy-IT manual); P-E plays once, P-L plays while HIGH.
const int REC = 25;
const int PLAYE = 26;

void setup() {
  pinMode(REC, OUTPUT);
  pinMode(PLAYE, OUTPUT);
  digitalWrite(REC, HIGH);       // record for 5 seconds (the set recording time is 10 s)
  delay(5000);
  digitalWrite(REC, LOW);
  delay(500);
  digitalWrite(PLAYE, HIGH);     // play the recording once
  delay(100);
  digitalWrite(PLAYE, LOW);
}

void loop() {
}
