// Two-team scoreboard on a Pico 2. HOME button GP14, AWAY button GP15, RESET GP16
// (all pull-up, pressed = LOW). OLED 128x32 on I2C0 (SDA GP4, SCL GP5).
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int HOME_PIN = 14;
const int AWAY_PIN = 15;
const int RESET_PIN = 16;
const int WIN_SCORE = 11;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

int home = 0, away = 0;
bool lastHome = HIGH, lastAway = HIGH, lastReset = HIGH;

void draw() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("HOME");
  display.setCursor(80, 0);
  display.print("AWAY");
  display.setTextSize(2);
  display.setCursor(8, 12);
  display.print(home);
  display.setCursor(88, 12);
  display.print(away);
  if (home >= WIN_SCORE || away >= WIN_SCORE) {
    display.setTextSize(1);
    display.setCursor(40, 0);
    display.print(home > away ? "HOME WINS" : "AWAY WINS");
  }
  display.display();
}

void setup() {
  pinMode(HOME_PIN, INPUT_PULLUP);
  pinMode(AWAY_PIN, INPUT_PULLUP);
  pinMode(RESET_PIN, INPUT_PULLUP);
  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);
  }
  draw();
}

void loop() {
  bool h = digitalRead(HOME_PIN);
  bool a = digitalRead(AWAY_PIN);
  bool r = digitalRead(RESET_PIN);
  bool changed = false;

  if (lastHome == HIGH && h == LOW && home < 99) { home++; changed = true; }
  if (lastAway == HIGH && a == LOW && away < 99) { away++; changed = true; }
  if (lastReset == HIGH && r == LOW) { home = 0; away = 0; changed = true; }

  if (changed) {
    Serial.print("home ");
    Serial.print(home);
    Serial.print("  away ");
    Serial.println(away);
    draw();
    delay(30);
  }
  lastHome = h;
  lastAway = a;
  lastReset = r;
  delay(10);
}
