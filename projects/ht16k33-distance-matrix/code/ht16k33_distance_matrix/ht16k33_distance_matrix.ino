// Distance bar: Joy-IT US01 (GPIO mode, TRIG D9, ECHO D10), 8x8 HT16K33 matrix on I2C (0x70), buzzer D12.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

Adafruit_8x8matrix matrix = Adafruit_8x8matrix();

const int PIN_TRIG = 9;
const int PIN_ECHO = 10;
const int PIN_BUZZ = 12;

const int NEAR_CM = 5;     // bar full at this distance
const int FAR_CM = 40;     // bar empty at this distance

unsigned long lastBeepMs = 0;
int lastRows = -1;

long readDistanceCm() {
  digitalWrite(PIN_TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(PIN_TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(PIN_TRIG, LOW);
  unsigned long echoUs = pulseIn(PIN_ECHO, HIGH, 30000UL);   // 30 ms is about 5 m
  if (echoUs == 0) return -1;                                 // no echo
  return echoUs / 58;                                          // round trip, 58 us per cm
}

// Rows of the bar (0 to 8) for a distance: closer means more rows.
int rowsFor(long cm) {
  if (cm < 0) return 0;
  if (cm <= NEAR_CM) return 8;
  if (cm >= FAR_CM) return 0;
  return map(cm, FAR_CM, NEAR_CM, 0, 8);
}

void drawBar(int rows) {
  matrix.clear();
  for (int y = 7; y >= 8 - rows; y--) {
    for (int x = 0; x < 8; x++) {
      matrix.drawPixel(x, y, LED_ON);
    }
  }
  matrix.writeDisplay();
}

void beepFor(long cm) {
  if (cm < 0 || cm > 10) {
    digitalWrite(PIN_BUZZ, LOW);
    return;
  }
  // gap between beeps shrinks from 600 ms at 10 cm to 60 ms at 0 cm
  unsigned long gap = map(cm, 0, 10, 60, 600);
  if (millis() - lastBeepMs > gap) {
    lastBeepMs = millis();
    digitalWrite(PIN_BUZZ, HIGH);
    delay(30);
    digitalWrite(PIN_BUZZ, LOW);
  }
}

void setup() {
  pinMode(PIN_TRIG, OUTPUT);
  pinMode(PIN_ECHO, INPUT);
  pinMode(PIN_BUZZ, OUTPUT);
  digitalWrite(PIN_BUZZ, LOW);
  Serial.begin(9600);

  matrix.begin(0x70);
  matrix.setBrightness(4);
  matrix.clear();
  matrix.writeDisplay();
}

void loop() {
  long cm = readDistanceCm();
  int rows = rowsFor(cm);

  if (rows != lastRows) {
    lastRows = rows;
    drawBar(rows);
  }
  beepFor(cm);

  Serial.print("distance cm: ");
  Serial.println(cm);
  delay(60);
}
