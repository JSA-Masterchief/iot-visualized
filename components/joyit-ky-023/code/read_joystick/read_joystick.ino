// Read the KY-023 joystick: VRx on A0, VRy on A1 (analog, 0 to 1023) and the push switch SW on pin 2.
// The datasheet says SW goes from LOW to HIGH when the stick is pressed.
const int VRX_PIN = A0;
const int VRY_PIN = A1;
const int SW_PIN = 2;

void setup() {
  pinMode(SW_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int x = analogRead(VRX_PIN);
  int y = analogRead(VRY_PIN);
  int pressed = digitalRead(SW_PIN);
  Serial.print("X ");
  Serial.print(x);
  Serial.print("  Y ");
  Serial.print(y);
  Serial.print("  button ");
  Serial.println(pressed == HIGH ? "pressed" : "released");
  delay(200);
}
