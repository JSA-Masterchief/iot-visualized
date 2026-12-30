// Wave switch: a hand within NEAR_CM toggles the LED once; the hand must leave before the next toggle.
// Wiring: HC-SR04 VCC -> 5V, GND -> GND_1, TRIG -> D2, ECHO -> D3
//         LED anode -> 220 Ohm -> D9, cathode -> GND_2

const int TRIG = 2;
const int ECHO = 3;
const int LIGHT = 9;
const float NEAR_CM = 12.0;
bool lightOn = false;
bool handThere = false;

float readCm() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  unsigned long us = pulseIn(ECHO, HIGH, 30000UL);
  if (us == 0) return 999.0;
  return us / 58.0;
}

void setup() {
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  pinMode(LIGHT, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  bool near = readCm() < NEAR_CM;
  if (near && !handThere) {          // a hand has just arrived
    lightOn = !lightOn;
    digitalWrite(LIGHT, lightOn);
    Serial.println(lightOn ? "on" : "off");
  }
  handThere = near;
  delay(60);
}
