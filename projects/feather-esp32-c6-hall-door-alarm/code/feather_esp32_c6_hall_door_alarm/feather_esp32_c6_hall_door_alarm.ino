// Door alarmOn with a linear Hall sensor on a Feather ESP32-C6: sensor SIG on A0, buzzer on 7, alarmOn LED on 0 (through 220 Ohm).
const int HALL_PIN = A0;
const int BUZZ_PIN = 7;
const int LED_PIN = 0;
const int THRESHOLD = 150;          // ADC counts away from the learned value that count as open
const unsigned long CONFIRM_MS = 800;

int learned = 0;
unsigned long awayAt = 0;
bool alarmOn = false;

int readAverage() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(HALL_PIN);
  return sum / 16;
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  analogReadResolution(12);
  delay(1000);
  learned = readAverage();          // the door is shut while the sketch starts
  Serial.println("LEARNED");
  Serial.println(learned);
}

void loop() {
  int now = readAverage();
  bool away = abs(now - learned) > THRESHOLD;

  if (away) {
    if (awayAt == 0) awayAt = millis();
    if (!alarmOn && millis() - awayAt > CONFIRM_MS) {   // the door has been open for a moment
      alarmOn = true;
      Serial.println("DOOR OPEN");
    }
  } else {
    awayAt = 0;
    if (alarmOn) Serial.println("door shut again");
    alarmOn = false;
  }

  digitalWrite(LED_PIN, alarmOn ? HIGH : LOW);
  if (alarmOn) tone(BUZZ_PIN, 2000, 250); else noTone(BUZZ_PIN);
  delay(150);
}
