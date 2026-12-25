// Rotary menu on a 128x32 OLED: turn the knob to move, press it to pick.
// Wiring: encoder A -> D2, B -> D3, C -> GND_1, SW1 -> D4, SW2 -> GND_2
//         OLED VIN -> 5V, GND -> GND_3, SCL -> SCL, SDA -> SDA
// Libraries: "Adafruit SSD1306", "Adafruit GFX Library"

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int PIN_A = 2;
const int PIN_B = 3;
const int PIN_SW = 4;
const int N = 3;
const char* ITEMS[N] = {"Start", "Settings", "About"};

Adafruit_SSD1306 display(128, 32, &Wire, -1);
int sel = 0;
int lastA;

void drawMenu() {
  display.clearDisplay();
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("Menu ");
  display.print(sel + 1);
  display.print(" of ");
  display.print(N);
  display.setTextSize(2);
  display.setCursor(0, 12);
  display.print(ITEMS[sel]);
  display.display();
}

void showPick() {
  display.clearDisplay();
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("You picked:");
  display.setTextSize(2);
  display.setCursor(0, 12);
  display.print(ITEMS[sel]);
  display.display();
  delay(1200);
}

void setup() {
  pinMode(PIN_A, INPUT_PULLUP);
  pinMode(PIN_B, INPUT_PULLUP);
  pinMode(PIN_SW, INPUT_PULLUP);
  lastA = digitalRead(PIN_A);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) {}                             // no screen: check SDA, SCL and power
  }
  display.setTextColor(SSD1306_WHITE);
  drawMenu();
}

void loop() {
  int a = digitalRead(PIN_A);
  if (a != lastA) {
    lastA = a;
    if (a == LOW) {                             // falling edge on A: B gives the direction
      if (digitalRead(PIN_B) == HIGH) sel = (sel + 1) % N;
      else sel = (sel + N - 1) % N;
      drawMenu();
      delay(2);                                 // let the contacts settle
    }
  }
  if (digitalRead(PIN_SW) == LOW) {
    delay(30);
    while (digitalRead(PIN_SW) == LOW) {}
    showPick();
    drawMenu();
  }
}
