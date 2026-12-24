// QTR-8RC reflectance array: charge each sensor line, let it decay, time the decay (the RC method).
// Wiring: OUT1 -> D2, OUT2 -> D3, ... OUT8 -> D9, LEDON -> D10, VCC -> 5V, GND -> GND.

const uint8_t SENSOR_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};   // OUT1 .. OUT8
const int LED_ON_PIN = 10;
const unsigned long TIMEOUT_US = 3000;

unsigned long readSensor(uint8_t pin) {
  pinMode(pin, OUTPUT);
  digitalWrite(pin, HIGH);          // charge the line
  delayMicroseconds(10);
  pinMode(pin, INPUT);              // let it decay through the phototransistor
  unsigned long start = micros();
  while (digitalRead(pin) == HIGH && micros() - start < TIMEOUT_US) {
  }
  return micros() - start;          // short = bright surface, long = dark
}

void setup() {
  Serial.begin(9600);
  pinMode(LED_ON_PIN, OUTPUT);
  digitalWrite(LED_ON_PIN, HIGH);   // IR emitters on
}

void loop() {
  for (int i = 0; i < 8; i++) {
    Serial.print(readSensor(SENSOR_PIN[i]));
    Serial.print(i < 7 ? " " : "\n");
  }
  delay(200);
}
