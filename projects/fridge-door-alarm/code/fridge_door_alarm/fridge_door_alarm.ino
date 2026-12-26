// Fridge door and temperature alarm: beeps when the door is left open or the inside stays too warm.
// Wiring: DS18B20 VDD -> 5V, GND -> GND_1, DQ -> D2, and a 4.7 kOhm resistor from DQ to 5V
//         Grove magnetic switch: VCC -> 5V, GND -> GND_2, SIG -> D3 (HIGH while the magnet is near)
//         Grove buzzer: VCC -> 5V, GND -> GND_2, SIG -> D6
//         LED: A -> D9 via 220 Ohm, K -> GND_3
// Libraries: OneWire, DallasTemperature

#include <OneWire.h>
#include <DallasTemperature.h>

const int DQ_PIN = 2;
const int DOOR_PIN = 3;
const int BUZZER_PIN = 6;
const int LED_PIN = 9;

const float WARM_LIMIT_C = 8.0;                     // choose the limit for your own fridge
const unsigned long DOOR_LIMIT_MS = 30000UL;        // door open this long: alarm
const unsigned long WARM_LIMIT_MS = 600000UL;       // too warm for this long (10 minutes): alarm
const unsigned long READ_EVERY_MS = 2000UL;         // longer than the 750 ms a 12-bit conversion takes

OneWire bus(DQ_PIN);
DallasTemperature sensors(&bus);

unsigned long doorOpenedAt = 0;
unsigned long warmSince = 0;
unsigned long lastRead = 0;
bool doorOpen = false;
bool warm = false;
bool sensorOk = true;
bool beeping = false;

void setBeep(bool on) {
  if (on == beeping) return;                        // only act on a change, so the tone is not restarted
  beeping = on;
  if (on) tone(BUZZER_PIN, 2300);                   // the buzzer is loudest near 2300 Hz
  else noTone(BUZZER_PIN);
}

void readTemperature(unsigned long now) {
  float c = sensors.getTempCByIndex(0);             // result of the conversion started last time
  sensors.requestTemperatures();                    // start the next one, without waiting for it
  sensorOk = (c != DEVICE_DISCONNECTED_C);

  bool warmNow = sensorOk && c > WARM_LIMIT_C;
  if (warmNow && !warm) warmSince = now;
  warm = warmNow;

  Serial.print(doorOpen ? "door open, " : "door closed, ");
  if (sensorOk) {
    Serial.print(c, 1);
    Serial.println(" C");
  } else {
    Serial.println("no reading: check the sensor and its 4.7 kOhm pull-up");
  }
}

void setup() {
  Serial.begin(9600);
  pinMode(DOOR_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  sensors.begin();
  sensors.setWaitForConversion(false);              // keep loop() running while the sensor measures
  sensors.requestTemperatures();
  lastRead = millis();
}

void loop() {
  unsigned long now = millis();

  bool open = (digitalRead(DOOR_PIN) == LOW);       // no magnet near the switch
  if (open && !doorOpen) doorOpenedAt = now;
  doorOpen = open;

  if (now - lastRead >= READ_EVERY_MS) {
    lastRead = now;
    readTemperature(now);
  }

  bool doorAlarm = doorOpen && now - doorOpenedAt >= DOOR_LIMIT_MS;
  bool warmAlarm = warm && now - warmSince >= WARM_LIMIT_MS;

  // Door: a short beep every second. Too warm or no sensor: a short beep every 5 seconds.
  if (doorAlarm) setBeep(now % 1000 < 150);
  else if (warmAlarm || !sensorOk) setBeep(now % 5000 < 150);
  else setBeep(false);

  // LED: fast blink = no sensor, on = an alarm is active, off = all fine.
  if (!sensorOk) digitalWrite(LED_PIN, now % 400 < 200);
  else digitalWrite(LED_PIN, doorAlarm || warmAlarm);

  delay(20);                                        // also hides the reed switch's contact bounce
}
