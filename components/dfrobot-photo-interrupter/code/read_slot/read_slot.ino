// Read the DFR1129 photo interrupter on D2 and print when the beam is broken.
const int SLOT_PIN = 2;

void setup() {
  pinMode(SLOT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int state = digitalRead(SLOT_PIN);
  Serial.println(state == HIGH ? "beam clear" : "beam broken");
  delay(200);
}
