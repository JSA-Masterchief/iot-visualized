// Silent vibrating timer: each press adds a minute; after 2 quiet seconds the countdown starts.
// Wiring: vibration module SIG -> D9, VCC -> 5V, GND -> GND_1
//         button on D2 (other leg GND_2)

const int BUZZ = 9;
const int ADD = 2;
const unsigned long IDLE_MS = 2000;     // quiet time before the countdown starts
int minutes = 0;
unsigned long lastPress = 0;
unsigned long endsAt = 0;
bool counting = false;

void buzz_pulses() {
  for (int i = 0; i < 3; i++) {
    digitalWrite(BUZZ, HIGH);
    delay(700);
    digitalWrite(BUZZ, LOW);
    delay(400);
  }
}

void setup() {
  pinMode(BUZZ, OUTPUT);
  pinMode(ADD, INPUT_PULLUP);
  digitalWrite(BUZZ, LOW);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(ADD) == LOW) {
    delay(30);
    while (digitalRead(ADD) == LOW) delay(10);
    if (minutes < 9) minutes++;
    lastPress = millis();
    counting = false;
    Serial.print("timer: ");
    Serial.print(minutes);
    Serial.println(" min (waiting)");
  }

  if (minutes > 0 && !counting && millis() - lastPress > IDLE_MS) {
    counting = true;
    endsAt = millis() + minutes * 60000UL;
    Serial.println("counting down");
  }

  if (counting && millis() >= endsAt) {
    Serial.println("time is up");
    buzz_pulses();
    counting = false;
    minutes = 0;
  }
  delay(20);
}
