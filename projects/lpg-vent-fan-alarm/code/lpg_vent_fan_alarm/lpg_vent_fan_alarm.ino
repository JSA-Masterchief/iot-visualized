// LPG alarm with a vent fan. MQ-6 on A0, relay SIG D8 (fan), buzzer D12, LED D13, mute button D11.
// 16x2 LCD on the I2C bus at 0x27.

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

const int PIN_GAS = A0;
const int PIN_RELAY = 8;
const int PIN_BUZZ = 12;
const int PIN_LED = 13;
const int PIN_MUTE = 11;

const unsigned long WARMUP_MS = 60000UL;
const unsigned long MUTE_MS = 60000UL;

const int WARN_LEVEL = 60;      // rise above clean air that starts the warning
const int ALARM_LEVEL = 120;    // rise above clean air that starts the alarm
const int CLEAR_LEVEL = 30;     // fall below this to clear (hysteresis)

int baseline = 0;
int level = 0;
bool fanOn = false;
bool alarmOn = false;
bool warning = false;
unsigned long startMs = 0;
unsigned long muteUntil = 0;
unsigned long lastScreenMs = 0;
unsigned long lastBlinkMs = 0;
bool blinkState = false;
bool lastMute = HIGH;

int averageGas(int samples) {
  long sum = 0;
  for (int i = 0; i < samples; i++) {
    sum += analogRead(PIN_GAS);
    delay(50);
  }
  return sum / samples;
}

void setup() {
  pinMode(PIN_RELAY, OUTPUT);
  pinMode(PIN_BUZZ, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_MUTE, INPUT_PULLUP);
  digitalWrite(PIN_RELAY, LOW);
  digitalWrite(PIN_BUZZ, LOW);
  digitalWrite(PIN_LED, LOW);

  lcd.init();
  lcd.backlight();
  lcd.print("LPG gas start");
  startMs = millis();
}

void calibrate() {
  lcd.clear();
  lcd.print("CALIBRATING...");
  baseline = averageGas(20);     // the room's clean-air reading
}

void readLevel() {
  int raw = analogRead(PIN_GAS);
  level = raw - baseline;
  if (level < 0) level = 0;
}

void updateStates() {
  if (!warning && level >= WARN_LEVEL) warning = true;
  if (warning && level < CLEAR_LEVEL) {
    warning = false;
    alarmOn = false;
  }
  if (!alarmOn && level >= ALARM_LEVEL) alarmOn = true;
  if (alarmOn && level < CLEAR_LEVEL) alarmOn = false;
  fanOn = alarmOn;
}

void driveOutputs() {
  digitalWrite(PIN_RELAY, fanOn ? HIGH : LOW);     // relay on = fan runs
  bool muted = millis() < muteUntil;
  if (alarmOn && !muted) {
    digitalWrite(PIN_BUZZ, HIGH);
  } else {
    digitalWrite(PIN_BUZZ, LOW);
  }
  if (warning && millis() - lastBlinkMs > 300) {
    lastBlinkMs = millis();
    blinkState = !blinkState;
  }
  if (!warning) blinkState = false;
  digitalWrite(PIN_LED, (alarmOn || blinkState) ? HIGH : LOW);
}

void checkMute() {
  bool now = digitalRead(PIN_MUTE);
  if (lastMute == HIGH && now == LOW) {
    muteUntil = millis() + MUTE_MS;
  }
  lastMute = now;
}

void showScreen() {
  lcd.setCursor(0, 0);
  lcd.print("LPG ");
  lcd.print(level);
  lcd.print("        ");
  lcd.setCursor(0, 1);
  if (alarmOn) {
    lcd.print("ALARM FAN ON    ");
  } else if (warning) {
    lcd.print("WARNING         ");
  } else {
    lcd.print("CLEAR           ");
  }
}

void loop() {
  unsigned long now = millis();

  if (now - startMs < WARMUP_MS) {
    if (now - lastScreenMs > 1000) {
      lastScreenMs = now;
      lcd.setCursor(0, 0);
      lcd.print("WARMING UP ");
      lcd.print((WARMUP_MS - (now - startMs)) / 1000);
      lcd.print("s   ");
      lcd.setCursor(0, 1);
      lcd.print("keep it in clean air");
    }
    digitalWrite(PIN_RELAY, LOW);
    digitalWrite(PIN_BUZZ, LOW);
    digitalWrite(PIN_LED, LOW);
    return;
  }

  if (baseline == 0) {
    calibrate();
    lcd.clear();
    return;
  }

  checkMute();
  readLevel();
  updateStates();
  driveOutputs();

  if (now - lastScreenMs > 500) {
    lastScreenMs = now;
    showScreen();
  }
  delay(20);
}
