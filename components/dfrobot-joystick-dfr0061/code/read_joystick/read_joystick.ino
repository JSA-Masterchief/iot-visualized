// Print the DFR0061 joystick: X on A0, Y on A1 (analog) and the press switch on D2 (digital).
const int X_PIN = A0;
const int Y_PIN = A1;
const int Z_PIN = 2;

void setup() {
  pinMode(Z_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int x = analogRead(X_PIN);
  int y = analogRead(Y_PIN);
  int pressed = digitalRead(Z_PIN);
  Serial.print("x ");
  Serial.print(x);
  Serial.print(" y ");
  Serial.print(y);
  Serial.print(" z ");
  Serial.println(pressed);
  delay(100);
}
