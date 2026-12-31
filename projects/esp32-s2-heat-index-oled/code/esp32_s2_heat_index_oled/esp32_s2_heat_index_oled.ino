// Feels-like display on an ESP32-S2: DHT22 on GPIO12, 128x32 OLED on I2C (SDA GPIO6, SCL GPIO7), warning LED on GPIO11.
#include <Wire.h>
#include <DHT.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int DHT_PIN = 12;
const int SDA_PIN = 6;
const int SCL_PIN = 7;
const int WARN_LED = 11;
const float WARN_C = 32.0;

DHT dht(DHT_PIN, DHT22);
Adafruit_SSD1306 display(128, 32, &Wire, -1);

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  pinMode(WARN_LED, OUTPUT);
  dht.begin();
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.println("Starting...");
  display.display();
  delay(2000);                       // the DHT22 needs about 2 s after power-up
}

void loop() {
  float t = dht.readTemperature();   // Celsius
  float h = dht.readHumidity();
  if (isnan(t) || isnan(h)) {
    Serial.println("sensor read failed, retrying");
    delay(2000);
    return;
  }
  float feels = dht.computeHeatIndex(t, h, false);   // false = Celsius in, Celsius out

  Serial.print("temp "); Serial.print(t, 1);
  Serial.print(" C, humidity "); Serial.print(h, 0);
  Serial.print(" %, feels like "); Serial.print(feels, 1);
  Serial.println(" C");

  display.clearDisplay();
  display.setCursor(0, 0);
  display.print("T "); display.print(t, 1); display.print("C  H "); display.print(h, 0); display.print("%");
  display.setCursor(0, 16);
  display.setTextSize(1);
  display.print("Feels like "); display.print(feels, 1); display.print("C");
  display.display();

  digitalWrite(WARN_LED, feels >= WARN_C ? HIGH : LOW);
  delay(2000);                       // the DHT22 gives new readings at most every 2 s
}
