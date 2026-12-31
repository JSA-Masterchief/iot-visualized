// Aquarium controller: heater with hysteresis, timed filter pump, temperature alarm.
// Wiring: DS18B20 VDD -> 5V, GND -> GND_B1, DQ -> D4, 4.7 kOhm from DQ to 5V
//         relay module VCC -> 5V, GND -> GND_B2, IN1 -> D22 (heater), IN2 -> D23 (pump), active HIGH
//         LCD (I2C, 0x27) VCC -> 5V, GND -> GND_B1, SDA -> D20, SCL -> D21
//         menu button one leg -> D2, diagonal leg -> GND_B2 (INPUT_PULLUP, press reads LOW)
//         passive buzzer + -> D8, - -> GND_B2
//         alarm LED anode through 220 Ohm -> D9, cathode -> GND_B2

#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <OneWire.h>
#include <DallasTemperature.h>

const int PROBE_PIN = 4;
const int HEATER_RELAY = 22;
const int PUMP_RELAY = 23;
const int MENU_PIN = 2;
const int BUZZER_PIN = 8;
const int ALARM_LED = 9;

const float SAFE_LOW = 18.0;
const float SAFE_HIGH = 30.0;
const float HYSTERESIS_C = 0.3;
const float SETPOINT_STEP = 0.5;
const float SETPOINT_MIN = 20.0;
const float SETPOINT_MAX = 30.0;

const unsigned long PUMP_CYCLE_MS = 3600000UL;   // one hour
const unsigned long PUMP_ON_MS = 600000UL;       // the pump runs for the first 10 minutes
const unsigned long READ_EVERY_MS = 2000;
const unsigned long HOLD_MS = 2000;
const unsigned long DEBOUNCE_MS = 30;
const unsigned long BEEP_EVERY_MS = 1000;

OneWire oneWire(PROBE_PIN);
DallasTemperature sensors(&oneWire);
LiquidCrystal_I2C lcd(0x27, 16, 2);

float setpoint = 25.0;
float tempC = 25.0;
bool heaterOn = false;
bool editing = false;
bool alarmActive = false;
bool alarmSilenced = false;
unsigned long lastRead = 0;
unsigned long lastBeep = 0;

// Menu button: returns 1 for a short press (on release), 2 for a hold of HOLD_MS (once).
int menuEvent(unsigned long now) {
  static bool lastRaw = false;
  static bool stable = false;
  static unsigned long changedAt = 0;
  static unsigned long pressedAt = 0;
  static bool holdFired = false;

  bool raw = (digitalRead(MENU_PIN) == LOW);
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = now;
  }
  if (now - changedAt >= DEBOUNCE_MS && raw != stable) {
    stable = raw;
    if (stable) {
      pressedAt = now;
      holdFired = false;
    } else if (!holdFired) {
      return 1;
    }
  }
  if (stable && !holdFired && now - pressedAt >= HOLD_MS) {
    holdFired = true;
    return 2;
  }
  return 0;
}

void setRelay(int pin, bool on) {
  digitalWrite(pin, on ? HIGH : LOW);   // the module's inputs are active HIGH
}

// Each line is padded to 16 characters so old text is wiped out.
void showScreen() {
  lcd.setCursor(0, 0);
  if (alarmActive && !alarmSilenced) {
    lcd.print("ALARM ");
    lcd.print(tempC, 1);
    lcd.print("C      ");
  } else {
    lcd.print("T ");
    lcd.print(tempC, 1);
    lcd.print("C heat ");
    lcd.print(heaterOn ? "ON " : "off");
  }

  lcd.setCursor(0, 1);
  if (editing) {
    lcd.print("SET ");
    lcd.print(setpoint, 1);
    lcd.print(" (edit)    ");
  } else {
    bool pumpOn = (millis() % PUMP_CYCLE_MS) < PUMP_ON_MS;
    lcd.print("S ");
    lcd.print(setpoint, 1);
    lcd.print(pumpOn ? " pump on " : " pump off");
  }
}

void setup() {
  pinMode(HEATER_RELAY, OUTPUT);
  pinMode(PUMP_RELAY, OUTPUT);
  pinMode(MENU_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(ALARM_LED, OUTPUT);
  setRelay(HEATER_RELAY, false);
  setRelay(PUMP_RELAY, false);
  sensors.begin();
  lcd.init();
  lcd.backlight();
  Serial.begin(9600);
}

void loop() {
  unsigned long now = millis();

  // Menu: a short press silences the alarm or edits the set-point; a hold toggles editing.
  int event = menuEvent(now);
  if (event == 2) {
    editing = !editing;
  } else if (event == 1) {
    if (editing) {
      setpoint += SETPOINT_STEP;
      if (setpoint > SETPOINT_MAX + 0.01) {
        setpoint = SETPOINT_MIN;
      }
    } else if (alarmActive) {
      alarmSilenced = true;
    }
  }

  if (now - lastRead >= READ_EVERY_MS) {
    lastRead = now;
    sensors.requestTemperatures();
    float reading = sensors.getTempCByIndex(0);
    if (reading > -100.0 && reading < 84.0) {     // -127 is "no sensor", 85 is the power-up value
      tempC = reading;
    }

    // Heater with hysteresis: on below set-point minus the band, off above set-point plus the band.
    if (!heaterOn && tempC < setpoint - HYSTERESIS_C) {
      heaterOn = true;
    } else if (heaterOn && tempC > setpoint + HYSTERESIS_C) {
      heaterOn = false;
    }
    setRelay(HEATER_RELAY, heaterOn);

    // The alarm holds until the temperature is back inside the safe range.
    bool outOfRange = (tempC < SAFE_LOW || tempC > SAFE_HIGH);
    alarmActive = outOfRange;
    if (!outOfRange) {
      alarmSilenced = false;
    }
    Serial.print("temp ");
    Serial.print(tempC, 1);
    Serial.print(" set ");
    Serial.print(setpoint, 1);
    Serial.print(heaterOn ? " heat on" : " heat off");
    Serial.println(alarmActive ? " ALARM" : "");
  }

  // The filter pump runs for the first part of every cycle.
  setRelay(PUMP_RELAY, (now % PUMP_CYCLE_MS) < PUMP_ON_MS);

  bool sounding = alarmActive && !alarmSilenced;
  digitalWrite(ALARM_LED, sounding ? HIGH : LOW);
  if (sounding && now - lastBeep >= BEEP_EVERY_MS) {
    lastBeep = now;
    tone(BUZZER_PIN, 2000, 300);
  }

  static unsigned long lastScreen = 0;
  if (now - lastScreen >= 250) {
    lastScreen = now;
    showScreen();
  }
}
