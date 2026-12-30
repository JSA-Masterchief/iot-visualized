// Laser water-level bucket: a VL53L1X looks down at the water; four LEDs show the level.
// Wiring: VL53L1X VIN -> 5V, GND -> GND_1, SCL -> A5, SDA -> A4 (GPIO and XSHUT empty)
//         LEDs on D8..D11, each through 220 Ohm; cathodes to GND_2
// Libraries: "Adafruit VL53L1X"

#include <Wire.h>
#include <Adafruit_VL53L1X.h>

Adafruit_VL53L1X vl53 = Adafruit_VL53L1X();
const int LEDS[4] = {8, 9, 10, 11};
const int EMPTY_MM = 400;               // distance to the empty bucket's floor (change to your bucket)
const int FULL_MM = 60;                 // distance to the surface when the bucket is full

int readMm() {
  unsigned long start = millis();
  while (millis() - start < 1000) {
    if (vl53.dataReady()) {
      int mm = vl53.distance();
      vl53.clearInterrupt();
      return mm;
    }
  }
  return -1;
}

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(LEDS[i], OUTPUT);
  if (!vl53.begin(0x29, &Wire)) {
    Serial.println("VL53L1X not found: check wiring");
    while (true) {}
  }
  vl53.startRanging();
  vl53.setTimingBudget(100);
}

void loop() {
  long sum = 0;
  int good = 0;
  for (int i = 0; i < 4; i++) {         // average four readings
    int mm = readMm();
    if (mm > 0) {
      sum += mm;
      good++;
    }
  }
  if (good == 0) {
    Serial.println("no reading");
    return;
  }
  int distance = sum / good;
  int lit = map(constrain(distance, FULL_MM, EMPTY_MM), EMPTY_MM, FULL_MM, 0, 4);
  lit = constrain(lit, 0, 4);
  for (int i = 0; i < 4; i++) {
    digitalWrite(LEDS[i], i < lit ? HIGH : LOW);
  }

  Serial.print(distance);
  Serial.print(" mm to surface, LEDs ");
  Serial.println(lit);
}
