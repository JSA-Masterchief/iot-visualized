// DFRobot DRI0002 L298N board: M1 -> D4, E1 -> D5 (PWM), M2 -> D7, E2 -> D6 (PWM), GND -> GND.
// Motors on the M1 and M2 screw terminals; motor supply (4.8-46 V) on VS and GND; logic supply 6.5-12 V on VD (or short the VD=VS jumper).

const int M1 = 4, E1 = 5, M2 = 7, E2 = 6;

void setup() {
  pinMode(M1, OUTPUT); pinMode(E1, OUTPUT);
  pinMode(M2, OUTPUT); pinMode(E2, OUTPUT);
}

void loop() {
  digitalWrite(M1, LOW); analogWrite(E1, 200);   // M = 0 is forward, per the wiki
  digitalWrite(M2, LOW); analogWrite(E2, 200);
  delay(2000);
  analogWrite(E1, 0); analogWrite(E2, 0);
  delay(500);
  digitalWrite(M1, HIGH); analogWrite(E1, 200);  // M = 1 is back
  digitalWrite(M2, HIGH); analogWrite(E2, 200);
  delay(2000);
  analogWrite(E1, 0); analogWrite(E2, 0);
  delay(500);
}
