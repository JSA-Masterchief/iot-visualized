// Indoor weather: DHT22 temperature and humidity on a 16x2 LCD; the button switches C and F.
// Wiring: DHT22 VDD -> 5V, GND -> GND_1, DATA -> D6, DATA -> 5V through 10 kOhm
//         unit button on D7 (other leg GND_2)
//         LCD + contrast pot as in the squeeze meter project
// Libraries: DHT sensor library, Adafruit Unified Sensor, LiquidCrystal

#include <DHT.h>
#include <LiquidCrystal.h>

const int DHT_PIN = 6;
const int UNIT_BTN = 7;
DHT dht(DHT_PIN, DHT22);
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);
bool fahrenheit = false;

void setup() {
  pinMode(UNIT_BTN, INPUT_PULLUP);
  dht.begin();
  lcd.begin(16, 2);
  lcd.print("Starting...");
  delay(2000);                    // the DHT22 needs about 2 s after power-up
}

void loop() {
  if (digitalRead(UNIT_BTN) == LOW) {
    delay(30);
    fahrenheit = !fahrenheit;
    while (digitalRead(UNIT_BTN) == LOW) delay(10);
  }

  float h = dht.readHumidity();
  float t = dht.readTemperature(fahrenheit);

  lcd.setCursor(0, 0);
  if (isnan(t) || isnan(h)) {
    lcd.print("read failed     ");
    lcd.setCursor(0, 1);
    lcd.print("check wiring    ");
  } else {
    lcd.print("Temp ");
    lcd.print(t, 1);
    lcd.print(fahrenheit ? " F    " : " C    ");
    lcd.setCursor(0, 1);
    lcd.print("Humidity ");
    lcd.print(h, 0);
    lcd.print(" %   ");
  }
  delay(2000);
}
