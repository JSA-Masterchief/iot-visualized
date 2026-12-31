// Water flow totaliser: a flow sensor pulses on D2. Litres are counted and saved to EEPROM.
// Hold the reset button (D34) for 2 s to clear the total. The LED (D35) blinks with each pulse.
#include <EEPROM.h>
#include <LiquidCrystal.h>

LiquidCrystal lcd(40, 41, 42, 43, 44, 45);     // 16x2 on the same pins as the 20x4 builds
const byte FLOW_PIN = 2;                       // interrupt 0 on the Mega
const byte RESET_BTN = 34;
const byte PULSE_LED = 35;
const float PULSES_PER_LITRE = 5880.0;         // from the sensor wiki: 1 litre = 5880 pulses
const unsigned long SAVE_EVERY = 1000;         // save to EEPROM after this many new pulses

volatile unsigned long pulses = 0;
unsigned long savedPulses = 0;
unsigned long lastCount = 0;
unsigned long lastTick = 0;
unsigned long resetDownAt = 0;
int lastBtn = HIGH;
float flowLpm = 0;

void countPulse() {
  pulses++;
}

void setup() {
  pinMode(FLOW_PIN, INPUT);
  pinMode(RESET_BTN, INPUT_PULLUP);
  pinMode(PULSE_LED, OUTPUT);
  lcd.begin(16, 2);

  EEPROM.get(0, savedPulses);
  if (savedPulses == 0xFFFFFFFFUL) savedPulses = 0;   // blank EEPROM
  pulses = savedPulses;
  lastCount = pulses;
  attachInterrupt(digitalPinToInterrupt(FLOW_PIN), countPulse, RISING);
}

void loop() {
  // Reset: hold the button for 2 seconds.
  int b = digitalRead(RESET_BTN);
  if (lastBtn == HIGH && b == LOW) resetDownAt = millis();
  if (lastBtn == LOW && b == LOW && millis() - resetDownAt >= 2000 && resetDownAt != 0) {
    noInterrupts();
    pulses = 0;
    interrupts();
    savedPulses = 0;
    EEPROM.put(0, savedPulses);
    resetDownAt = 0;
  }
  lastBtn = b;

  unsigned long now = millis();
  if (now - lastTick >= 1000) {
    unsigned long p;
    noInterrupts();
    p = pulses;
    interrupts();
    unsigned long delta = p - lastCount;
    flowLpm = delta * 60.0 / PULSES_PER_LITRE;   // litres per minute over the last second
    lastCount = p;
    lastTick = now;

    if (p - savedPulses >= SAVE_EVERY) {
      EEPROM.put(0, p);
      savedPulses = p;
    }

    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("Total ");
    lcd.print(p / PULSES_PER_LITRE, 3);
    lcd.print(" L");
    lcd.setCursor(0, 1);
    lcd.print("Flow ");
    lcd.print(flowLpm, 1);
    lcd.print(" L/min");
    if (delta > 0) digitalWrite(PULSE_LED, HIGH);
    else digitalWrite(PULSE_LED, LOW);
  }
}
