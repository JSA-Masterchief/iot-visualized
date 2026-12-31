// Humidity alarm on the Arduino Nano 33 BLE Sense Rev2.
// The on-board HS3003 (temperature and humidity) and LPS22HB (pressure)
// are read over the board's internal I2C bus. The LED on D4 and the
// buzzer on D9 warn above 70 % humidity. The button on D2 changes which
// reading the monitor line shows first.
#include <Arduino_HS300x.h>
#include <Arduino_LPS22HB.h>

const int ALARM_LED = 4;
const int SIREN = 9;
const int MODE_BUTTON = 2;
const float HUMID_ON = 70.0;
const float HUMID_OFF = 65.0;

int shown = 0;             // 0 = all three, 1 = temperature, 2 = humidity, 3 = pressure
bool alarmOn = false;
bool lastButton = HIGH;
unsigned long lastRead = 0;

void setup() {
  Serial.begin(115200);
  pinMode(ALARM_LED, OUTPUT);
  pinMode(SIREN, OUTPUT);
  pinMode(MODE_BUTTON, INPUT_PULLUP);

  if (!HS300x.begin()) {
    Serial.println("humidity sensor not found");
    while (true) {}
  }
  if (!BARO.begin()) {
    Serial.println("pressure sensor not found");
    while (true) {}
  }
}

void loop() {
  bool button = digitalRead(MODE_BUTTON);
  if (button == LOW && lastButton == HIGH) {
    shown = (shown + 1) % 4;
    delay(30);
  }
  lastButton = button;

  if (millis() - lastRead < 2000) return;
  lastRead = millis();

  float tempC = HS300x.readTemperature();
  float humid = HS300x.readHumidity();
  float kPa = BARO.readPressure();

  if (alarmOn && humid < HUMID_OFF) alarmOn = false;
  if (!alarmOn && humid > HUMID_ON) alarmOn = true;

  digitalWrite(ALARM_LED, alarmOn ? HIGH : LOW);
  if (alarmOn) {
    tone(SIREN, 1800, 150);
  }

  if (shown == 0 || shown == 1) {
    Serial.print("temp C ");
    Serial.print(tempC, 1);
    Serial.print("  ");
  }
  if (shown == 0 || shown == 2) {
    Serial.print("humidity % ");
    Serial.print(humid, 1);
    Serial.print("  ");
  }
  if (shown == 0 || shown == 3) {
    Serial.print("pressure kPa ");
    Serial.print(kPa, 2);
  }
  Serial.println();
}
