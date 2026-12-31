// Timer-driven breathing LED on the Nucleo-64 G431RB.
// A hardware timer interrupt runs once a millisecond. Every few ticks it
// moves the LED brightness one step up or down. The pot on A0 sets how
// many ticks make one step, so the breath gets slower as the pot turns.
#include <HardwareTimer.h>

const int POT_PIN = A0;
const int LAMP_PIN = D9;

HardwareTimer *tick;
volatile int level = 0;
volatile int direction = 1;
volatile int tickCount = 0;
volatile int ticksPerStep = 1;     // 1..6 ticks per brightness step

void onTick() {
  tickCount++;
  if (tickCount < ticksPerStep) return;
  tickCount = 0;

  level += direction;
  if (level >= 255) { level = 255; direction = -1; }
  if (level <= 0)   { level = 0;   direction = 1; }
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  pinMode(LAMP_PIN, OUTPUT);

  tick = new HardwareTimer(TIM6);
  tick->setOverflow(1000, HERTZ_FORMAT);   // one interrupt per millisecond
  tick->attachInterrupt(onTick);
  tick->resume();
}

void loop() {
  ticksPerStep = map(analogRead(POT_PIN), 0, 4095, 1, 6);
  analogWrite(LAMP_PIN, level);

  static unsigned long lastPrint = 0;
  if (millis() - lastPrint >= 1000) {
    lastPrint = millis();
    Serial.print("half breath about ");
    Serial.print(255 * ticksPerStep);
    Serial.println(" ms");
  }
  delay(5);
}
