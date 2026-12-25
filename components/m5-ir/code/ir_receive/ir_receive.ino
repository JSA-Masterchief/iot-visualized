// Print the IR receiver level
// Reads the IR receiver's output on D2 and prints each change.
// The unit demodulates a 38 kHz carrier in hardware, so the output is a plain level, not a 38 kHz signal.
// Wiring: IR_RX -> D2
const int RX = 2;
int last = -1;

void setup() {
  pinMode(RX, INPUT);
  Serial.begin(9600);
}

void loop() {
  int now = digitalRead(RX);
  if (now != last) {
    Serial.println(now == HIGH ? "level HIGH" : "level LOW");
    last = now;
  }
}
