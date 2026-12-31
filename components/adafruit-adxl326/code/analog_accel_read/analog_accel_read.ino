// Read the three analog outputs of the accelerometer board and print them as volts.
// Wiring: Vin -> 5V, GND -> GND, Xout -> A0, Yout -> A1, Zout -> A2. The outputs are ratiometric to the board's 3.3V
// (0g is at half of it, 1.65V), so the Arduino's 5V reading is scaled by 5.0 / 1023.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float x = analogRead(A0) * 5.0 / 1023.0;
  float y = analogRead(A1) * 5.0 / 1023.0;
  float z = analogRead(A2) * 5.0 / 1023.0;
  Serial.print("X ");
  Serial.print(x, 3);
  Serial.print(" V   Y ");
  Serial.print(y, 3);
  Serial.print(" V   Z ");
  Serial.print(z, 3);
  Serial.println(" V");
  delay(200);
}
