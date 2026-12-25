// Reads Unit Joystick X, Y and button over I2C.
// Reads the X, Y and button bytes from Unit Joystick (I2C address 0x52) and prints them.
// Wiring: SDA -> SDA, SCL -> SCL, plus 5V and GND on an Uno.
// The docs give register 0x52 with 3 bytes: [0] X value, [1] Y value, [2] button (0 or 1).
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  Wire.beginTransmission(0x52);
  Wire.write(0x52);
  if (Wire.endTransmission() != 0) {
    Serial.println("No answer from the joystick. Check the wiring.");
    delay(1000);
    return;
  }
  Wire.requestFrom(0x52, 3);
  if (Wire.available() >= 3) {
    int x = Wire.read();
    int y = Wire.read();
    int btn = Wire.read();
    Serial.print("x ");
    Serial.print(x);
    Serial.print("  y ");
    Serial.print(y);
    Serial.print("  button ");
    Serial.println(btn);
  }
  delay(200);
}
