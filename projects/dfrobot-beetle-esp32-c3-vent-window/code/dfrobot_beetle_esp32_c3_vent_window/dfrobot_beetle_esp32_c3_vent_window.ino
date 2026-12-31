// Greenhouse vent on a DFRobot Beetle ESP32-C3.
// TMP36 on IO1 (analog), vent servo signal IO7 (servo powered from VIN), status LED IO4 (through 220 Ohm),
// buzzer IO6, hand button IO5 to GND.
const int TEMP_PIN = 1;
const int SERVO_PIN = 7;
const int LED_PIN = 4;
const int BUZZ_PIN = 6;
const int BUTTON_PIN = 5;
const float OPEN_C = 28.0;     // the vent opens above this
const float SHUT_C = 25.0;     // and shuts again below this (a gap stops it flapping)
const float ALARM_C = 35.0;    // buzzer above this

int vent = 0;                  // servo angle: 0 = shut, 90 = open
bool manual = false;
bool lastButton = HIGH;
int lastAngle = -1;

void setVent(int deg) {
  if (deg == lastAngle) return;
  lastAngle = deg;
  int us = map(deg, 0, 180, 500, 2500);
  ledcWrite(SERVO_PIN, (uint32_t)us * 65535UL / 20000UL);
}

float readCelsius() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(TEMP_PIN);
  float volts = (sum / 16.0) * 3.3 / 4095.0;
  return (volts - 0.5) * 100.0;   // TMP36: 500 mV at 0 C, 10 mV per degree
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  ledcAttach(SERVO_PIN, 50, 16);
  setVent(0);
}

void loop() {
  bool button = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && button == LOW) {      // hand override: flip the vent
    vent = (vent == 0) ? 90 : 0;
    manual = true;
    delay(30);
  }
  lastButton = button;

  float c = readCelsius();
  if (manual) {                                   // a hand override holds until the greenhouse crosses a limit
    if ((vent == 90 && c < SHUT_C) || (vent == 0 && c > OPEN_C)) manual = false;
  } else {                                        // automatic: open and shut with hysteresis
    if (c > OPEN_C) vent = 90;
    else if (c < SHUT_C) vent = 0;
  }
  setVent(vent);
  digitalWrite(LED_PIN, vent == 90 ? HIGH : LOW);

  if (c > ALARM_C) tone(BUZZ_PIN, 2000, 200);
  Serial.print("temp "); Serial.print(c, 1);
  Serial.print(" C  vent "); Serial.print(vent);
  Serial.println(manual ? " manual" : " auto");
  delay(500);
}
