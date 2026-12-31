// Distance meter on the WeAct Black Pill F411.
// A VL53L0X on I2C (PB6 SCL, PB7 SDA) reads distance. An SSD1306 OLED on the
// same bus shows the reading and a bar. The button on PB12 sets the zero point.
#include <Wire.h>
#include <Adafruit_VL53L0X.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int ZERO_BUTTON = PB12;
const int BAR_FULL_MM = 1000;

Adafruit_VL53L0X sensor;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

int zeroMm = 0;
bool lastButton = HIGH;

void setup() {
  Serial.begin(115200);
  pinMode(ZERO_BUTTON, INPUT_PULLUP);
  Wire.begin();

  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  if (!sensor.begin()) {
    display.clearDisplay();
    display.setCursor(0, 0);
    display.print("NO VL53L0X");
    display.display();
    while (true) {}
  }
}

void loop() {
  bool button = digitalRead(ZERO_BUTTON);
  VL53L0X_RangingMeasurementData_t m;
  sensor.rangingTest(&m, false);
  bool valid = (m.RangeStatus != 4);
  int mm = valid ? m.RangeMilliMeter : 0;

  if (button == LOW && lastButton == HIGH) {
    zeroMm = mm;
    delay(30);
  }
  lastButton = button;

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);

  if (!valid) {
    display.print("OUT OF RANGE");
  } else {
    int shown = mm - zeroMm;
    display.print("DIST ");
    display.print(shown);
    display.print(" mm");

    int bar = map(constrain(mm, 0, BAR_FULL_MM), 0, BAR_FULL_MM, 0, 124);
    display.drawRect(0, 22, 128, 8, SSD1306_WHITE);
    display.fillRect(2, 24, bar, 4, SSD1306_WHITE);
    Serial.println(shown);
  }
  display.display();
  delay(100);
}
