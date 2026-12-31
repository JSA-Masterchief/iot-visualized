// Seven-segment stopwatch on an ESP32-C3: 1.2 inch HT16K33 backpack on I2C (SDA GPIO4, SCL GPIO5),
// start/stop button GPIO7 to GND, reset button GPIO6 to GND.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

const int SDA_PIN = 4;
const int SCL_PIN = 5;
const int GO_PIN = 7;
const int RESET_PIN = 6;

Adafruit_7segment display;
bool running = false;
unsigned long startedAt = 0;       // millis() when the current run began
unsigned long banked = 0;          // milliseconds counted before the last stop

unsigned long elapsed() {
  return banked + (running ? millis() - startedAt : 0);
}

bool pressed(int pin, bool &was) {
  bool now = digitalRead(pin) == LOW;
  bool hit = now && !was;
  was = now;
  return hit;
}

void setup() {
  Serial.begin(115200);
  pinMode(GO_PIN, INPUT_PULLUP);
  pinMode(RESET_PIN, INPUT_PULLUP);
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(0x70);
  display.setBrightness(8);
  display.print(0, DEC);
  display.writeDisplay();
}

void loop() {
  static bool goWas = false, resetWas = false;
  if (pressed(GO_PIN, goWas)) {
    if (running) {
      banked = elapsed();
      running = false;
    } else {
      startedAt = millis();
      running = true;
    }
    delay(30);
  }
  if (pressed(RESET_PIN, resetWas) && !running) {
    banked = 0;
  }

  unsigned long totalSec = elapsed() / 1000;
  int minutes = (totalSec / 60) % 100;
  int seconds = totalSec % 60;
  int value = minutes * 100 + seconds;

  display.print(value, DEC);
  display.drawColon(running ? (millis() / 500) % 2 == 0 : true);   // the colon blinks while running
  display.writeDisplay();
  delay(50);
}
