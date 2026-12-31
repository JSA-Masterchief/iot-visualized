// Touch toggle: an MPR121 on electrodes E0 to E3 flips the LEDs on D2 to D5 on each new touch.
#include <Wire.h>
#include <Adafruit_MPR121.h>

Adafruit_MPR121 cap = Adafruit_MPR121();
const byte LED_PIN[4] = {2, 3, 4, 5};
bool ledOn[4] = {false, false, false, false};
uint16_t lastTouched = 0;

void setup() {
  Serial.begin(115200);
  for (byte i = 0; i < 4; i++) pinMode(LED_PIN[i], OUTPUT);
  if (!cap.begin(0x5A)) {
    Serial.println("MPR121 not found");
    while (true) delay(100);
  }
}

void loop() {
  uint16_t touched = cap.touched();
  for (byte i = 0; i < 4; i++) {
    bool isTouched = touched & (1 << i);
    bool wasTouched = lastTouched & (1 << i);
    if (isTouched && !wasTouched) {          // a new touch flips the LED
      ledOn[i] = !ledOn[i];
      digitalWrite(LED_PIN[i], ledOn[i] ? HIGH : LOW);
      Serial.print("E");
      Serial.print(i);
      Serial.println(ledOn[i] ? " on" : " off");
    }
  }
  lastTouched = touched;
  delay(30);
}
