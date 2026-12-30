// Plant thirst lights: a capacitive soil probe lights wet, okay or dry LEDs.
// Wiring: soil VCC -> 5V, GND -> GND_2, SIG -> A0
//         LEDs: wet on D2, okay on D3, dry on D4, each through 220 Ohm to GND_1
// The probe reads higher when it is drier. DRY_AT and WET_AT are example values:
// replace them with your own readings in air and in water (the module's wiki gives none).

const int SOIL = A0;
const int WET_LED = 2;
const int OK_LED = 3;
const int DRY_LED = 4;
const int DRY_AT = 520;
const int WET_AT = 260;

void setup() {
  pinMode(WET_LED, OUTPUT);
  pinMode(OK_LED, OUTPUT);
  pinMode(DRY_LED, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(SOIL);
  int pct = constrain(map(raw, DRY_AT, WET_AT, 0, 100), 0, 100);

  digitalWrite(DRY_LED, pct < 30);
  digitalWrite(OK_LED, pct >= 30 && pct < 60);
  digitalWrite(WET_LED, pct >= 60);

  Serial.print(raw);
  Serial.print(" -> ");
  Serial.print(pct);
  Serial.println("%");
  delay(1000);
}
