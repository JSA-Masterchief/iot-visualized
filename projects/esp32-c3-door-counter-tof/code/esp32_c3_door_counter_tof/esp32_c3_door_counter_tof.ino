// Doorway people counter on an ESP32-C3: VL53L0X and 128x32 OLED on I2C (SDA GPIO4, SCL GPIO5), blink LED on GPIO6.
#include <Wire.h>
#include <Adafruit_VL53L0X.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SDA_PIN = 4;
const int SCL_PIN = 5;
const int LED_PIN = 6;
const int TRIGGER_MM = 700;      // closer than this means something is in the doorway
const int CLEAR_MM = 900;        // must be farther than this before the next count

Adafruit_VL53L0X laser;
Adafruit_SSD1306 display(128, 32, &Wire, -1);
int people = 0;
bool blocked = false;

void drawCount(int distance) {
  display.clearDisplay();
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.print("IN ");
  display.print(people);
  display.setTextSize(1);
  display.setCursor(0, 22);
  display.print("distance ");
  display.print(distance);
  display.print(" mm");
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
  if (!laser.begin()) {
    Serial.println("VL53L0X not found: check the wires");
    while (true) delay(1000);
  }
  drawCount(0);
}

void loop() {
  VL53L0X_RangingMeasurementData_t reading;
  laser.rangingTest(&reading, false);
  int mm = (reading.RangeStatus != 4) ? reading.RangeMilliMeter : 8190;   // 4 means out of range

  if (!blocked && mm < TRIGGER_MM) {
    blocked = true;                       // something entered the beam
  } else if (blocked && mm > CLEAR_MM) {
    blocked = false;                      // the beam is clear again: count one person
    people++;
    digitalWrite(LED_PIN, HIGH);
    delay(150);
    digitalWrite(LED_PIN, LOW);
    Serial.print("count ");
    Serial.println(people);
  }

  drawCount(mm);
  delay(60);
}
