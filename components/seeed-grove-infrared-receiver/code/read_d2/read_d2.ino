// Print every change on the Grove infrared receiver's output (D2), with the time between changes.
// The wiki does not give the idle level, so this sketch shows what your module does.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). Point the Grove infrared emitter at it on D3.

const int IR_PIN = 2;
int last = -1;
unsigned long lastChange = 0;

void setup() {
  pinMode(IR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int level = digitalRead(IR_PIN);
  if (level != last) {
    unsigned long now = micros();
    Serial.print(level == HIGH ? "HIGH after " : "LOW after ");
    Serial.print(now - lastChange);
    Serial.println(" us");
    lastChange = now;
    last = level;
  }
}
