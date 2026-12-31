// Unit Grove to Grove: switches the 5 V output on and off and prints the analog current reading.
// The docs' example defines the on state as HIGH on PWR_EN. The reading is raw: convert it with the docs' example.
// Wiring: Grove black to GND, red to 5V, yellow (PWR_EN) to D4, white (Analog Output) to A0.
#define PWR_EN_PIN 4

void setup() {
  Serial.begin(9600);
  pinMode(PWR_EN_PIN, OUTPUT);
  digitalWrite(PWR_EN_PIN, LOW);
}

void loop() {
  digitalWrite(PWR_EN_PIN, HIGH);   // output on
  for (int i = 0; i < 10; i++) {
    Serial.print("on  raw ");
    Serial.println(analogRead(A0));
    delay(200);
  }
  digitalWrite(PWR_EN_PIN, LOW);    // output off
  for (int i = 0; i < 10; i++) {
    Serial.print("off raw ");
    Serial.println(analogRead(A0));
    delay(200);
  }
}
