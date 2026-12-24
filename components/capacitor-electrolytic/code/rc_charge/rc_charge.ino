// Watch a capacitor charge through a resistor (an RC curve) on A0.
// Wiring: D8 -> 10 kOhm -> A0 -> capacitor + ; capacitor - -> GND
// With 10 kOhm and 100 uF the time constant is 1 s: about 63 % after 1 s.

const int CHARGE = 8;
unsigned long t0;

void setup() {
  Serial.begin(9600);
  pinMode(CHARGE, OUTPUT);
  digitalWrite(CHARGE, LOW);
  delay(6000);                         // let it discharge first
  digitalWrite(CHARGE, HIGH);          // start charging
  t0 = millis();
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print((millis() - t0) / 1000.0, 2);
  Serial.print(" s  ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(200);
}
