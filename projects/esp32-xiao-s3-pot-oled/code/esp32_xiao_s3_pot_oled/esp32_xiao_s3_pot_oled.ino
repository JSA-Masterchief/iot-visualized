// Pot meter on a XIAO ESP32-S3: a potentiometer on pad D0 drives a bar graph on a 128 x 32 OLED.
// Wiring: pot ends to GND and 3V3, wiper to D0. OLED VIN to 3V3, GND to GND, SCL to D5, SDA to D4.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int POT_PIN = D0;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

void setup() {
  Serial.begin(115200);
  Wire.begin(D4, D5);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("No OLED at 0x3C. Check D4 (SDA), D5 (SCL), 3V3 and GND.");
    while (true) delay(1000);
  }
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  int mv = analogReadMilliVolts(POT_PIN);
  int barWidth = map(constrain(mv, 0, 3300), 0, 3300, 0, 124);

  display.clearDisplay();
  display.setTextSize(1);
  display.setCursor(0, 2);
  display.print("Pot ");
  display.print(mv);
  display.print(" mV");
  display.drawRect(2, 18, 124, 10, SSD1306_WHITE);
  display.fillRect(2, 18, barWidth, 10, SSD1306_WHITE);
  display.display();

  Serial.println(mv);
  delay(100);
}
