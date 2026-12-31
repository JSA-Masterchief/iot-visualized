// Read the KY-003 Hall sensor (A3144) on pin 7 (Joy-IT Arduino example). LOW means a magnetic field is detected.
int Digital_Input = 7;

void setup() {
  pinMode(Digital_Input, INPUT);
  Serial.begin(9600);
}

void loop() {
  int Digital = digitalRead(Digital_Input);
  Serial.print("Magnetic field");
  Serial.println(Digital == 1 ? " not detected" : " detected");
  delay(1000);
}
