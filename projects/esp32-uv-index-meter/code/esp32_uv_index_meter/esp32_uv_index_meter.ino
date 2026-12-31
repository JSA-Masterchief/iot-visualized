// UV index meter on a DFRobot FireBeetle ESP32.
// ML8511 SIG on A0 (GPIO36). OLED on SDA GPIO21 / SCL GPIO22.
// Warning LED on D7 (GPIO13).
// The scale below is a rough linear map of the sensor's 1.0 to 2.9 V range,
// not a calibrated UV index.

#include <Wire.h>
#include <Adafruit_SSD1306.h>

const int UV_PIN = 36;
const int LED_PIN = 13;
const int DARK_MV = 990;      // the sensor's output in darkness
const int FULL_MV = 2900;     // the sensor's output near its top range

Adafruit_SSD1306 display(128, 32, &Wire, -1);

int averageMilliVolts() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogReadMilliVolts(UV_PIN);
  return sum / 16;
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  Wire.begin(21, 22);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
}

void loop() {
  int mv = averageMilliVolts();
  int index = constrain(map(mv, DARK_MV, FULL_MV, 0, 15), 0, 15);
  digitalWrite(LED_PIN, index >= 6 ? HIGH : LOW);

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("UV sensor ");
  display.print(mv);
  display.print(" mV");
  display.setCursor(0, 11);
  display.print("UV index ~");
  display.print(index);
  display.setCursor(0, 22);
  display.print(index >= 6 ? "High: cover up" : (index >= 3 ? "Moderate" : "Low"));
  display.display();

  Serial.printf("%d mV  index ~%d\n", mv, index);
  delay(1000);
}
