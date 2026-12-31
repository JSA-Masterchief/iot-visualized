// Joystick spotlight on an ESP32. KY-023 on GPIO36 (X), GPIO39 (Y), SW on GPIO34 (HIGH when pressed).
// LEDs: red GPIO25, green GPIO26, blue GPIO27. Clear button GPIO23 to GND.
// Up lights red, left or right lights green, down lights blue, a stick press lights all three.

const int PIN_X = 36;
const int PIN_Y = 39;
const int PIN_SW = 34;
const int PIN_RED = 25;
const int PIN_GREEN = 26;
const int PIN_BLUE = 27;
const int PIN_CLEAR = 23;

const int DEADZONE = 500;     // ADC counts (0 to 4095) either side of the centre

int centreX = 2048;
int centreY = 2048;
bool cleared = false;         // set by the clear button; the stick must return to centre to undo it
bool lastClear = HIGH;

void calibrate() {
  long sx = 0, sy = 0;
  for (int i = 0; i < 50; i++) {
    sx += analogRead(PIN_X);
    sy += analogRead(PIN_Y);
    delay(10);
  }
  centreX = sx / 50;
  centreY = sy / 50;
  Serial.print("centre x ");
  Serial.print(centreX);
  Serial.print(" y ");
  Serial.println(centreY);
}

void setup() {
  pinMode(PIN_SW, INPUT);
  pinMode(PIN_CLEAR, INPUT_PULLUP);
  pinMode(PIN_RED, OUTPUT);
  pinMode(PIN_GREEN, OUTPUT);
  pinMode(PIN_BLUE, OUTPUT);
  Serial.begin(115200);
  delay(300);
  calibrate();
}

void loop() {
  bool clearNow = digitalRead(PIN_CLEAR);
  if (lastClear == HIGH && clearNow == LOW) cleared = true;
  lastClear = clearNow;

  int dx = analogRead(PIN_X) - centreX;
  int dy = analogRead(PIN_Y) - centreY;
  bool pressed = digitalRead(PIN_SW) == HIGH;
  bool centred = abs(dx) < DEADZONE && abs(dy) < DEADZONE && !pressed;

  if (centred) cleared = false;      // back at rest: the next push works again

  bool up = dy < -DEADZONE;          // the stick's up direction; swap the sign if your stick reads the other way
  bool down = dy > DEADZONE;
  bool side = abs(dx) > DEADZONE;

  bool red = false, green = false, blue = false;
  if (pressed) {
    red = green = blue = true;
  } else if (!cleared) {
    red = up;
    green = side;
    blue = down;
  }

  digitalWrite(PIN_RED, red ? HIGH : LOW);
  digitalWrite(PIN_GREEN, green ? HIGH : LOW);
  digitalWrite(PIN_BLUE, blue ? HIGH : LOW);
  delay(20);
}
