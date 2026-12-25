// PIR alarm: an HC-SR501 sees motion, and the LED stays on for 5 s after the last trigger.
// Wiring: PIR VCC to 5V, OUT to GPIO27 (the OUT pin is 3.3 V), GND to GND.
//         LED anode to GPIO26 through 220 Ohm, cathode to GND.

const int PIR_PIN = 27;
const int LED_PIN = 26;
const unsigned long HOLD_MS = 5000;       // keep the alarm on this long after motion stops
const unsigned long WARMUP_MS = 60000;    // the HC-SR501 needs about a minute to settle

unsigned long lastMotion = 0;
bool alarmOn = false;

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);

  Serial.println("Warming up for 60 s. Keep still.");
  delay(WARMUP_MS);
  Serial.println("Armed.");
}

void loop() {
  if (digitalRead(PIR_PIN) == HIGH) {
    if (!alarmOn) {
      Serial.println("Motion!");
    }
    lastMotion = millis();
    alarmOn = true;
  }

  if (alarmOn && millis() - lastMotion > HOLD_MS) {
    alarmOn = false;
    Serial.println("Clear.");
  }

  digitalWrite(LED_PIN, alarmOn ? HIGH : LOW);
  delay(20);
}
