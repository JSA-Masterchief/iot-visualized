// Three-key touch pad: three Grove touch sensors on GPIO32, GPIO33 and GPIO25.
// Each sensor's output is HIGH while a finger is near its pad.
// Wiring: sensors VCC to 3V3, GND to GND. Lamp anode to GPIO13 through 220 Ohm, cathode to GND.
const int KEY_PINS[3] = {32, 33, 25};
const int LAMP_PIN = 13;

bool wasTouched[3] = {false, false, false};

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 3; i++) {
    pinMode(KEY_PINS[i], INPUT);
  }
  pinMode(LAMP_PIN, OUTPUT);
  digitalWrite(LAMP_PIN, LOW);
}

void loop() {
  bool anyTouched = false;
  for (int i = 0; i < 3; i++) {
    bool touched = digitalRead(KEY_PINS[i]) == HIGH;
    if (touched && !wasTouched[i]) {
      Serial.print("Key ");
      Serial.println(i + 1);
    }
    wasTouched[i] = touched;
    if (touched) anyTouched = true;
  }
  digitalWrite(LAMP_PIN, anyTouched ? HIGH : LOW);
  delay(20);
}
