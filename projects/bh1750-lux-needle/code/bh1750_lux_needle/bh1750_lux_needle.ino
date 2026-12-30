// Light meter with a needle: a BH1750 reads lux and a 28BYJ-48 turns the needle to match on a 0 to 1000 lux dial.
// Wiring: BH1750 VIN -> 5V, GND -> GND_2, SCL -> SCL, SDA -> SDA (ADDR empty)
//         ULN2003A IN1-IN4 -> D8-D11, E -> GND_1, COM -> 5V; motor RED -> 5V, BLUE/PINK/YELLOW/ORANGE -> OUT1-OUT4
// Libraries: "BH1750", "Stepper" (ships with the IDE)

#include <Wire.h>
#include <BH1750.h>
#include <Stepper.h>

BH1750 lightMeter;
const int STEPS_PER_REV = 2048;      // full turn of the output shaft (approximate for this motor)
const int DIAL_STEPS = 1024;         // half a turn: the needle sweeps 180 degrees across the dial
const float MAX_LUX = 1000.0;
Stepper motor(STEPS_PER_REV, 8, 10, 9, 11);   // IN1, IN3, IN2, IN4 order

long needleStep = 0;                 // where the needle is, counted from power-up

void setup() {
  Serial.begin(9600);
  motor.setSpeed(12);                // RPM; the 28BYJ-48 skips steps above about 15
  Wire.begin();
  if (!lightMeter.begin()) {
    Serial.println("BH1750 not found: check wiring");
    while (true) {}
  }
}

void loop() {
  float lux = lightMeter.readLightLevel();
  if (lux < 0) {
    Serial.println("read failed");
    delay(1000);
    return;
  }
  float fraction = constrain(lux / MAX_LUX, 0.0, 1.0);
  long target = (long)(fraction * DIAL_STEPS);

  motor.step((int)(target - needleStep));
  needleStep = target;

  Serial.print(lux, 0);
  Serial.println(" lux");
  delay(500);
}
