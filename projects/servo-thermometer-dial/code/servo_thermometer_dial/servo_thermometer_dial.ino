// Servo thermometer: the arm points at the temperature, 0 degrees at 10 C and 180 degrees at 40 C.
// Wiring: TMP36 VS -> 5V, VOUT -> A0, GND -> GND_1
//         servo VCC -> 5V, GND -> GND_2, SIG -> D9
// Library: Servo

#include <Servo.h>

Servo dial;

void setup() {
  dial.attach(9);
  Serial.begin(9600);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 10; i++) {          // average 10 readings to steady the arm
    sum += analogRead(A0);
    delay(10);
  }
  float volts = (sum / 10.0) * 5.0 / 1023.0;
  float celsius = (volts - 0.5) * 100.0;
  int angle = constrain(map((long)(celsius * 10), 100, 400, 0, 180), 0, 180);
  dial.write(angle);

  Serial.print(celsius, 1);
  Serial.print(" C -> ");
  Serial.println(angle);
  delay(500);
}
