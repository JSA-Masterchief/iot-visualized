// A Qwiic joystick steers a servo: push the stick sideways and the servo turns. Press it to re-centre.
// Wiring: joystick VCC -> 3V3, GND -> GND_1, SDA -> SDA, SCL -> SCL
//         servo SIG -> D9, VCC -> 5V, GND -> GND_2
// Libraries: "SparkFun Qwiic Joystick Arduino Library", "Servo"

#include <Wire.h>
#include <SparkFun_Qwiic_Joystick_Arduino_Library.h>
#include <Servo.h>

JOYSTICK joystick;
Servo steer;
const int SERVO_PIN = 9;

void setup() {
  Serial.begin(9600);
  Wire.begin();
  if (!joystick.begin()) {
    Serial.println("Joystick not found: check 3V3, GND, SDA and SCL");
    while (true) {}
  }
  steer.attach(SERVO_PIN);
  steer.write(90);
}

void loop() {
  if (joystick.getButton() == 0) {            // the button reads 0 while pressed
    steer.write(90);
    while (joystick.getButton() == 0) {}      // wait until it is released
    delay(200);
    return;
  }
  int x = joystick.getHorizontal();           // 0 to 1023
  steer.write(map(x, 0, 1023, 0, 180));
  delay(15);
}
