// Stepper camera slider with an encoder menu, on a DFRobot FireBeetle ESP32.
// ULN2003 inputs IN1..IN4 on D2 (GPIO25), D3 (GPIO26), D4 (GPIO27), D7 (GPIO13).
// Rotary encoder A on DI (GPIO16), B on LRCK (GPIO17), push on BCLK (GPIO14).
// Run LED on DO (GPIO4). OLED on SDA GPIO21 / SCL GPIO22.

#include <Wire.h>
#include <Adafruit_SSD1306.h>

const int IN_PINS[4] = {25, 26, 27, 13};
const int ENC_A = 16, ENC_B = 17, ENC_SW = 14;
const int RUN_LED = 4;
const int STEPS_PER_TURN = 4096;      // half-step mode, 1:64 gear

const uint8_t SEQ[8][4] = {
  {1, 0, 0, 0}, {1, 1, 0, 0}, {0, 1, 0, 0}, {0, 1, 1, 0},
  {0, 0, 1, 0}, {0, 0, 1, 1}, {0, 0, 0, 1}, {1, 0, 0, 1}
};

Adafruit_SSD1306 display(128, 32, &Wire, -1);

int speedRpm = 6;                     // 1 to 15
int turns = 2;                        // 1 to 10
int item = 0;                         // 0 SPEED, 1 TURNS, 2 RUN
bool editing = false;
bool running = false;
int phase = 0;
int lastA = HIGH;
bool lastSw = HIGH;
String message = "";
unsigned long lastDraw = 0;

void stepOnce(int dir) {
  static int idx = 0;
  idx = (idx + dir + 8) % 8;
  for (int i = 0; i < 4; i++) digitalWrite(IN_PINS[i], SEQ[idx][i]);
}

void coilsOff() {
  for (int i = 0; i < 4; i++) digitalWrite(IN_PINS[i], LOW);
}

unsigned long stepDelayUs() {
  return 60000000UL / ((unsigned long)speedRpm * STEPS_PER_TURN);
}

// Move the slider a number of steps. Returns false if the button stopped it.
bool moveSteps(long count, int dir) {
  unsigned long d = stepDelayUs();
  for (long i = 0; i < count; i++) {
    stepOnce(dir);
    delayMicroseconds(d);
    if (digitalRead(ENC_SW) == LOW) return false;
  }
  return true;
}

void runShot() {
  running = true;
  message = "Running";
  long total = (long)turns * STEPS_PER_TURN;
  bool ok = moveSteps(total, 1);
  if (ok) {
    coilsOff();
    delay(2000);
    ok = moveSteps(total, -1);
  }
  coilsOff();
  running = false;
  message = ok ? "Done" : "Stopped";
  digitalWrite(RUN_LED, LOW);
}

void draw() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  const char *names[3] = {"SPEED", "TURNS", "RUN"};
  for (int i = 0; i < 3; i++) {
    display.setCursor(0, i * 9);
    display.print(i == item ? (editing ? "*" : ">") : " ");
    display.print(names[i]);
    if (i == 0) { display.setCursor(70, i * 9); display.print(speedRpm); display.print(" rpm"); }
    if (i == 1) { display.setCursor(70, i * 9); display.print(turns); display.print(" turns"); }
  }
  display.setCursor(0, 24);
  display.print(message.length() ? message : "Press to edit or run");
  display.display();
}

void onTurn(int dir) {
  if (editing) {
    if (item == 0) speedRpm = constrain(speedRpm + dir, 1, 15);
    if (item == 1) turns = constrain(turns + dir, 1, 10);
  } else {
    item = constrain(item + dir, 0, 2);
  }
  message = "";
}

void onPress() {
  if (item == 2) {
    digitalWrite(RUN_LED, HIGH);
    runShot();
    return;
  }
  editing = !editing;
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 4; i++) pinMode(IN_PINS[i], OUTPUT);
  coilsOff();
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  pinMode(ENC_SW, INPUT_PULLUP);
  pinMode(RUN_LED, OUTPUT);
  digitalWrite(RUN_LED, LOW);
  Wire.begin(21, 22);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  draw();
}

void loop() {
  int a = digitalRead(ENC_A);
  if (a != lastA && a == LOW) {          // falling edge on A
    int dir = (digitalRead(ENC_B) == HIGH) ? 1 : -1;
    onTurn(dir);
    draw();
  }
  lastA = a;

  bool sw = digitalRead(ENC_SW);
  if (lastSw == HIGH && sw == LOW) {
    delay(20);
    onPress();
    draw();
  }
  lastSw = sw;

  if (millis() - lastDraw > 500) {
    lastDraw = millis();
    draw();
  }
}
