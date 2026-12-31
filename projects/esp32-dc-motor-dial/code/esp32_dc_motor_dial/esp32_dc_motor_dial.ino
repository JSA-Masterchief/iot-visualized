// DC motor direction dial on an Adafruit ESP32 Feather V2.
// HR8833 (DFRobot): IA1 on GPIO13, IA2 on GPIO27. Motor on MA1 / MA2.
// Dial wiper on A0 (GPIO26). The driver is driven with plain digital levels.

const int IA1 = 13;
const int IA2 = 27;
const int DIAL_PIN = 26;
const int DEAD_LOW = 1700;    // ADC values in this band count as centre (stop)
const int DEAD_HIGH = 2400;

int lastState = 0;            // -1 reverse, 0 stop, 1 forward

void drive(int state) {
  if (state == 1) {
    digitalWrite(IA1, HIGH);
    digitalWrite(IA2, LOW);
  } else if (state == -1) {
    digitalWrite(IA1, LOW);
    digitalWrite(IA2, HIGH);
  } else {
    digitalWrite(IA1, LOW);
    digitalWrite(IA2, LOW);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(IA1, OUTPUT);
  pinMode(IA2, OUTPUT);
  drive(0);
  analogReadResolution(12);
}

void loop() {
  int raw = analogRead(DIAL_PIN);
  int state;
  if (raw < DEAD_LOW) state = -1;
  else if (raw > DEAD_HIGH) state = 1;
  else state = 0;

  if (state != lastState) {
    drive(0);                 // brake for a moment before reversing
    delay(150);
    drive(state);
    lastState = state;
  }

  Serial.printf("dial=%d state=%d\n", raw, state);
  delay(100);
}
