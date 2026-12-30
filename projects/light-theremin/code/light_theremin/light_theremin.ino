// Light theremin: the LDR's voltage sets the pitch. Cover the sensor with a hand to drop the note.
// Wiring: LDR L1 -> 5V, L2 -> A0, and L2 -> GND_1 through 10 kOhm (the divider)
//         buzzer SIG -> D8, VCC -> 5V, GND -> GND_2

const int LDR = A0;
const int BUZZER = 8;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int light = analogRead(LDR);                 // more light, higher reading
  int hz = map(constrain(light, 50, 900), 50, 900, 200, 1500);
  tone(BUZZER, hz);
  Serial.println(light);
  delay(20);
}
