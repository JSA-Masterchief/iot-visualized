// Drinking-temperature alarm: MLX90614 (I2C 0x5A) and SSD1306 OLED (0x3C) on I2C0 (GP4 SDA, GP5 SCL).
// Buzzer GP15, reset button GP16 to GND.

#include <Wire.h>
#include <Adafruit_MLX90614.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

Adafruit_MLX90614 mlx = Adafruit_MLX90614();
Adafruit_SSD1306 display(128, 64, &Wire, -1);

const int PIN_BUZZ = 15;
const int PIN_BTN = 16;
const float DRINKABLE_C = 60.0;     // alarm when the mug cools to this
const float FULL_BAR_C = 90.0;      // bar is full at this temperature

float mugC = 0;
bool armed = false;                 // becomes true once the drink has been hotter than the threshold
bool alarming = false;
int beepsLeft = 0;
unsigned long lastBeepMs = 0;
bool buzzOn = false;
bool lastBtn = HIGH;
unsigned long lastReadMs = 0;

void drawScreen() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("MUG");
  display.setCursor(0, 12);
  display.setTextSize(2);
  display.print(mugC, 1);
  display.print(" C");

  int barWidth = map((int)constrain(mugC, 0, FULL_BAR_C), 0, (int)FULL_BAR_C, 0, 124);
  display.drawRect(2, 40, 124, 10, SSD1306_WHITE);
  display.fillRect(2, 40, barWidth, 10, SSD1306_WHITE);

  display.setTextSize(1);
  display.setCursor(0, 54);
  if (alarming) {
    display.print("READY: drink now");
  } else if (armed) {
    display.print("cooling down");
  } else {
    display.print("heating...");
  }
  display.display();
}

void checkButton() {
  bool now = digitalRead(PIN_BTN);
  if (lastBtn == HIGH && now == LOW) {
    alarming = false;
    armed = false;
    beepsLeft = 0;
    digitalWrite(PIN_BUZZ, LOW);
  }
  lastBtn = now;
}

void updateAlarm() {
  if (mugC > DRINKABLE_C + 5) armed = true;          // hot enough to count as a fresh cup
  if (armed && !alarming && mugC <= DRINKABLE_C) {
    alarming = true;
    beepsLeft = 6;                                   // three beeps: on and off
    lastBeepMs = millis();
  }
  if (alarming && beepsLeft > 0 && millis() - lastBeepMs > 250) {
    lastBeepMs = millis();
    buzzOn = !buzzOn;
    digitalWrite(PIN_BUZZ, buzzOn ? HIGH : LOW);
    beepsLeft--;
  }
  if (alarming && beepsLeft == 0) {
    digitalWrite(PIN_BUZZ, LOW);
  }
}

void setup() {
  pinMode(PIN_BUZZ, OUTPUT);
  pinMode(PIN_BTN, INPUT_PULLUP);
  digitalWrite(PIN_BUZZ, LOW);

  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  mlx.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) {
      // OLED not found at 0x3C
    }
  }
  display.clearDisplay();
  display.display();
}

void loop() {
  checkButton();
  if (millis() - lastReadMs > 500) {
    lastReadMs = millis();
    mugC = mlx.readObjectTempC();
    drawScreen();
  }
  updateAlarm();
  delay(10);
}
