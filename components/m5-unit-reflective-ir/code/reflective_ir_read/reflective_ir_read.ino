// Unit Reflective IR: digital output (docs: Digital Output) on the yellow wire, analog on the white wire.
// Wiring: Grove black to GND, red to 5V, yellow (Digital Output) to D2, white (Analog Output) to A0.
const int DIGITAL_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(DIGITAL_PIN, INPUT);
}

void loop() {
  int dig = digitalRead(DIGITAL_PIN);
  int ana = analogRead(A0);
  Serial.print("digital ");
  Serial.print(dig);
  Serial.print("   analog ");
  Serial.println(ana);
  delay(200);
}
