// Touch slider on an Adafruit ESP32 Feather V2 with an MPR121.
// MPR121 at 0x5A on the feather I2C pins. Electrodes E0 to E3 are the slider.
// LED on GPIO13 (E13) brightens with the finger position (PWM).

#include <Wire.h>
#include <Adafruit_MPR121.h>

const int LED_PIN = 13;
const int PADS = 4;

Adafruit_MPR121 cap = Adafruit_MPR121();
uint16_t lastTouched = 0;

void setup() {
  Serial.begin(115200);
  Wire.begin();
  if (!cap.begin(0x5A)) {
    Serial.println("MPR121 not found at 0x5A");
    while (true) delay(1000);
  }
  ledcAttach(LED_PIN, 5000, 8);
  ledcWrite(LED_PIN, 0);
  delay(1000);                    // let the sensor set its baseline
}

void loop() {
  uint16_t touched = cap.touched();

  int count = 0;
  int sum = 0;
  for (int i = 0; i < PADS; i++) {
    if (touched & (1 << i)) {
      count++;
      sum += i;
    }
  }

  if (count == 0) {
    ledcWrite(LED_PIN, 0);
  } else {
    // position 0 (left) to 3 (right), averaged over the touched pads
    float position = (float)sum / count;
    int level = map((int)(position * 100), 0, 300, 20, 255);
    ledcWrite(LED_PIN, level);
    Serial.printf("touched pads: %d  position %.2f\n", count, position);
  }

  lastTouched = touched;
  delay(50);
}
