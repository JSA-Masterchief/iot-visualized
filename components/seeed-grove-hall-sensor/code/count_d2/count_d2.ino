// Count changes on the Grove hall sensor's output (D2, interrupt 0). The wiki's demo uses interrupt 0 on D2.
// The wiki does not give the idle level or the pole that trips it, so this sketch prints the level after each change.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). Pass a magnet close to the sensor to test it.

const int HALL_PIN = 2;
volatile long events = 0;

void onChange() {
  events++;
}

void setup() {
  pinMode(HALL_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(HALL_PIN), onChange, CHANGE);
  Serial.begin(9600);
}

void loop() {
  noInterrupts();
  long count = events;
  interrupts();
  Serial.print("events ");
  Serial.print(count);
  Serial.print("  level ");
  Serial.println(digitalRead(HALL_PIN) == HIGH ? "HIGH" : "LOW");
  delay(250);
}
