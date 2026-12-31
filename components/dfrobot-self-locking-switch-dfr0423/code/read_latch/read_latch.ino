// Print the DFR0423 latch state on D2 each time it changes. One press sets it, the next press clears it.
const int LATCH_PIN = 2;
int last = -1;

void setup() {
  pinMode(LATCH_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int state = digitalRead(LATCH_PIN);
  if (state != last) {
    Serial.println(state == HIGH ? "latched on" : "latched off");
    last = state;
  }
  delay(20);
}
