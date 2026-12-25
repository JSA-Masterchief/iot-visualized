// Rotary menu on an OLED. The encoder's A and B lines are decoded with a state table, and the
// press switch ticks the highlighted item.
// Wiring: A to GPIO32, B to GPIO33, C to GND, SW1 to GPIO25, SW2 to GND.
//         OLED VIN to 3V3, GND to GND, SCL to GPIO22, SDA to GPIO21.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int PIN_A = 32;
const int PIN_B = 33;
const int PIN_SW = 25;
const int CLICK_TRANSITIONS = 4;   // transitions per detent: 4 for most encoders, 2 for some
const char* ITEMS[3] = {"Lights", "Fan", "Alarm"};
bool ticked[3] = {false, false, false};

Adafruit_SSD1306 display(128, 32, &Wire, -1);

// Indexed by (previous AB state << 2) | new AB state. Gives +1, -1 or 0 for each step.
const int8_t TRANSITION[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};
int lastState = 0;
int accumulated = 0;
int highlight = 0;
bool lastPressed = false;

void draw() {
  display.clearDisplay();
  display.setTextSize(1);
  for (int i = 0; i < 3; i++) {
    display.setCursor(0, i * 10 + 2);
    display.print(i == highlight ? "> " : "  ");
    display.print(ITEMS[i]);
    display.setCursor(80, i * 10 + 2);
    display.print(ticked[i] ? "ON" : "--");
  }
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_A, INPUT_PULLUP);
  pinMode(PIN_B, INPUT_PULLUP);
  pinMode(PIN_SW, INPUT_PULLUP);
  lastState = (digitalRead(PIN_A) << 1) | digitalRead(PIN_B);

  Wire.begin(21, 22);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("No OLED at 0x3C. Check SDA 21, SCL 22, 3V3 and GND.");
    while (true) delay(1000);
  }
  display.setTextColor(SSD1306_WHITE);
  draw();
}

void loop() {
  int state = (digitalRead(PIN_A) << 1) | digitalRead(PIN_B);
  int step = TRANSITION[(lastState << 2) | state];
  lastState = state;
  if (step != 0) {
    accumulated += step;
    if (accumulated >= CLICK_TRANSITIONS) {
      highlight = (highlight + 1) % 3;
      accumulated = 0;
      draw();
    } else if (accumulated <= -CLICK_TRANSITIONS) {
      highlight = (highlight + 2) % 3;
      accumulated = 0;
      draw();
    }
  }

  bool pressed = digitalRead(PIN_SW) == LOW;
  if (pressed && !lastPressed) {
    ticked[highlight] = !ticked[highlight];
    Serial.print(ITEMS[highlight]);
    Serial.println(ticked[highlight] ? " ON" : " OFF");
    draw();
    delay(30);                      // short debounce
  }
  lastPressed = pressed;
  delay(1);
}
