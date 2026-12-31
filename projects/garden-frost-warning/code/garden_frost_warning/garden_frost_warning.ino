// Garden frost warning with a DS18B20 probe, a set-point knob, an LED and a buzzer.
// Wiring: DS18B20 VDD -> 5V, GND -> GND_1, DQ -> D2, with a 4.7 kOhm pull-up from DQ to 5V
//         knob CCW -> GND_1, wiper -> A0, CW -> 5V (sets the frost level, 0 to 5 C)
//         passive buzzer + -> D8, - -> GND_2
//         LED anode through 220 Ohm -> D9, cathode -> GND_2

#include <OneWire.h>
#include <DallasTemperature.h>

const int PROBE_PIN = 2;
const int KNOB_PIN = A0;
const int BUZZER_PIN = 8;
const int LAMP_PIN = 9;
const float HYSTERESIS_C = 0.5;               // the warning clears this far above the level
const unsigned long READ_EVERY_MS = 2000;
const unsigned long BEEP_EVERY_MS = 10000;
const float RESET_VALUE_C = 85.0;             // the sensor's power-up value, not a real reading
const float DISCONNECTED_C = -127.0;          // what the library returns with no sensor

OneWire oneWire(PROBE_PIN);
DallasTemperature sensors(&oneWire);

bool frost = false;
unsigned long lastRead = 0;
unsigned long lastBeep = 0;

float levelFromKnob() {
  int raw = analogRead(KNOB_PIN);             // 0..1023
  return raw * 5.0 / 1023.0;                  // 0.0 to 5.0 C
}

void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LAMP_PIN, OUTPUT);
  Serial.begin(9600);
  sensors.begin();
}

void loop() {
  unsigned long now = millis();

  if (now - lastRead >= READ_EVERY_MS) {
    lastRead = now;
    sensors.requestTemperatures();            // takes about 750 ms at 12 bits
    float celsius = sensors.getTempCByIndex(0);
    float level = levelFromKnob();

    if (celsius <= DISCONNECTED_C + 0.1 || celsius >= RESET_VALUE_C) {
      Serial.println("no valid reading: check the probe, the wiring and the pull-up");
    } else {
      if (!frost && celsius <= level) {
        frost = true;
      } else if (frost && celsius > level + HYSTERESIS_C) {
        frost = false;
      }
      Serial.print("temp ");
      Serial.print(celsius, 1);
      Serial.print(" C   alarm at ");
      Serial.print(level, 1);
      Serial.print(" C   ");
      Serial.println(frost ? "FROST WARNING" : "ok");
    }
  }

  digitalWrite(LAMP_PIN, frost ? HIGH : LOW);
  if (frost && now - lastBeep >= BEEP_EVERY_MS) {
    lastBeep = now;
    tone(BUZZER_PIN, 2000, 400);
  }
}
