// 3D printer enclosure monitor: temperature with a fan relay, a door reed switch, an alarm.
// Wiring: DS18B20 VDD -> 5V, GND -> GND_B1, DQ -> D4, 4.7 kOhm from DQ to 5V
//         reed switch POS -> 5V, NEG -> GND_B2, SIG -> D5
//         fan relay module VCC -> 5V, GND -> GND_B2, IN1 -> D22 (active HIGH)
//         LCD (I2C, 0x27) VCC -> 5V, GND -> GND_B1, SDA -> D20, SCL -> D21
//         silence button one leg -> D3, diagonal leg -> GND_B2 (INPUT_PULLUP, press reads LOW)
//         passive buzzer + -> D8, - -> GND_B2
//         alarm LED anode through 220 Ohm -> D9, cathode -> GND_B2
// This is a learning monitor, not a fire alarm or a safety device.

#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <OneWire.h>
#include <DallasTemperature.h>

const int PROBE_PIN = 4;
const int DOOR_PIN = 5;
const int FAN_RELAY = 22;
const int SILENCE_PIN = 3;
const int BUZZER_PIN = 8;
const int ALARM_LED = 9;

// The reed switch's level when the door is shut. Check it with your module and change it if needed.
const int DOOR_CLOSED_LEVEL = LOW;

const float FAN_ON_C = 38.0;
const float FAN_OFF_C = 34.0;
const float ALARM_C = 50.0;
const float REARM_C = 45.0;
const unsigned long READ_EVERY_MS = 2000;
const unsigned long DOOR_WARN_MS = 5000;
const unsigned long BEEP_EVERY_MS = 1000;
const unsigned long DEBOUNCE_MS = 30;

OneWire oneWire(PROBE_PIN);
DallasTemperature sensors(&oneWire);
LiquidCrystal_I2C lcd(0x27, 16, 2);

float tempC = 25.0;
bool fanOn = false;
bool alarmOn = false;
bool silenced = false;
bool doorOpen = false;
unsigned long doorOpenedAt = 0;
unsigned long lastRead = 0;
unsigned long lastBeep = 0;
unsigned long lastScreen = 0;

// True on the press edge of the silence button, after a debounce.
bool silencePressed(unsigned long now) {
  static bool lastRaw = false;
  static bool stable = false;
  static unsigned long changedAt = 0;
  bool raw = (digitalRead(SILENCE_PIN) == LOW);
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = now;
  }
  if (now - changedAt >= DEBOUNCE_MS && raw != stable) {
    stable = raw;
    return raw;
  }
  return false;
}

void showScreen(unsigned long now) {
  lcd.setCursor(0, 0);
  if (alarmOn && !silenced) {
    lcd.print("HOT ");
    lcd.print(tempC, 1);
    lcd.print("C  press btn ");
  } else {
    lcd.print("Box ");
    lcd.print(tempC, 1);
    lcd.print("C fan ");
    lcd.print(fanOn ? "ON " : "off");
  }
  lcd.setCursor(0, 1);
  if (doorOpen && now - doorOpenedAt >= DOOR_WARN_MS) {
    lcd.print("DOOR OPEN       ");
  } else if (doorOpen) {
    lcd.print("door opening... ");
  } else {
    lcd.print("door closed     ");
  }
}

void setup() {
  pinMode(DOOR_PIN, INPUT_PULLUP);
  pinMode(SILENCE_PIN, INPUT_PULLUP);
  pinMode(FAN_RELAY, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(ALARM_LED, OUTPUT);
  digitalWrite(FAN_RELAY, LOW);
  sensors.begin();
  lcd.init();
  lcd.backlight();
  Serial.begin(9600);
}

void loop() {
  unsigned long now = millis();

  if (silencePressed(now) && alarmOn) {
    silenced = true;
    noTone(BUZZER_PIN);
  }

  if (now - lastRead >= READ_EVERY_MS) {
    lastRead = now;
    sensors.requestTemperatures();
    float reading = sensors.getTempCByIndex(0);
    if (reading > -100.0 && reading < 84.0) {      // -127 is no sensor, 85 is the power-up value
      tempC = reading;
    }

    // Fan with hysteresis.
    if (!fanOn && tempC >= FAN_ON_C) {
      fanOn = true;
    } else if (fanOn && tempC <= FAN_OFF_C) {
      fanOn = false;
    }
    digitalWrite(FAN_RELAY, fanOn ? HIGH : LOW);

    // Alarm when hot; re-arms only after the box has cooled below REARM_C.
    if (!alarmOn && tempC >= ALARM_C && !silenced) {
      alarmOn = true;
    } else if (alarmOn && tempC < REARM_C) {
      alarmOn = false;
      silenced = false;
    }

    Serial.print("box ");
    Serial.print(tempC, 1);
    Serial.print(fanOn ? " fan on" : " fan off");
    Serial.println(alarmOn ? " ALARM" : "");
  }

  // Door: the reed switch is open when its level differs from the closed level.
  bool isOpen = (digitalRead(DOOR_PIN) != DOOR_CLOSED_LEVEL);
  if (isOpen && !doorOpen) {
    doorOpenedAt = now;
  }
  doorOpen = isOpen;

  bool sounding = alarmOn && !silenced;
  digitalWrite(ALARM_LED, sounding ? HIGH : LOW);
  if (sounding && now - lastBeep >= BEEP_EVERY_MS) {
    lastBeep = now;
    tone(BUZZER_PIN, 2400, 300);
  }

  if (now - lastScreen >= 250) {
    lastScreen = now;
    showScreen(now);
  }
}
