// Tilt tamper alarm: records the upright state at power-up; any other state sounds the alarm.
// Wiring: tilt SIG -> D2, VCC -> 5V, GND -> GND_1
//         buzzer SIG -> D6, VCC -> 5V, GND -> GND_2
//         LED anode -> 220 Ohm -> D9, cathode -> GND_3

const int TILT = 2;
const int BEEP = 6;
const int LIGHT = 9;
int uprightState;

void setup() {
  pinMode(TILT, INPUT);
  pinMode(LIGHT, OUTPUT);
  Serial.begin(9600);
  delay(3000);                              // time to stand it upright
  uprightState = digitalRead(TILT);
  Serial.println("armed");
}

void loop() {
  if (digitalRead(TILT) != uprightState) {  // it has been moved
    digitalWrite(LIGHT, HIGH);
    tone(BEEP, 2300, 150);
    delay(150);
    digitalWrite(LIGHT, LOW);
    delay(150);
    Serial.println("tipped!");
  } else {
    digitalWrite(LIGHT, LOW);
    noTone(BEEP);
    delay(50);
  }
}
