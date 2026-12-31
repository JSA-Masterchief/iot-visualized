// Pot tug-of-war: the faster you turn your knob, the harder you pull the rope.
// Wiring: left pot CCW -> GND_1, wiper -> A0, CW -> 5V
//         right pot CCW -> GND_1, wiper -> A1, CW -> 5V
//         red LED (left) anode through 220 Ohm -> D9 (PWM), cathode -> GND_2
//         green LED (right) anode through 220 Ohm -> D6 (PWM), cathode -> GND_2
//         passive buzzer + -> D12, - -> GND_2
//         reset button one leg -> D2, diagonal leg -> GND_2 (INPUT_PULLUP, press reads LOW)

const int LEFT_POT = A0;
const int RIGHT_POT = A1;
const int LEFT_LED = 9;
const int RIGHT_LED = 6;
const int BUZZER_PIN = 12;
const int RESET_PIN = 2;

const unsigned long LOOP_MS = 20;        // one update every 20 ms
const int NOISE_COUNTS = 3;              // smaller knob changes are noise
const float PULL_PER_COUNT = 0.03;       // rope movement per count of knob movement
const float FRICTION = 0.985;            // the rope drifts back to the middle every loop
const float WIN_LIMIT = 10.0;            // rope position at which a side wins

float rope = 0.0;                        // negative = left is pulling, positive = right
int lastLeft = 0;
int lastRight = 0;
bool gameOver = false;
unsigned long lastUpdate = 0;
unsigned long lastPrint = 0;

void setRopeLeds() {
  float left = rope < 0 ? -rope : 0;
  float right = rope > 0 ? rope : 0;
  int leftLevel = constrain((int)(left / WIN_LIMIT * 255), 0, 255);
  int rightLevel = constrain((int)(right / WIN_LIMIT * 255), 0, 255);
  analogWrite(LEFT_LED, leftLevel);
  analogWrite(RIGHT_LED, rightLevel);
}

void printRope() {
  // A 21-character bar: the middle is 10, the left end is -10, the right end is +10.
  int pos = (int)(rope + WIN_LIMIT + 0.5);
  pos = constrain(pos, 0, 20);
  Serial.print("L [");
  for (int i = 0; i <= 20; i++) {
    Serial.print(i == pos ? '#' : (i == 10 ? '|' : '-'));
  }
  Serial.print("] R   rope ");
  Serial.println(rope, 1);
}

void startGame() {
  rope = 0.0;
  gameOver = false;
  setRopeLeds();
  noTone(BUZZER_PIN);
  Serial.println("New game. Turn a knob to start.");
}

void winner(bool leftWon) {
  gameOver = true;
  if (leftWon) {
    Serial.println("LEFT wins! Press reset to play again.");
    tone(BUZZER_PIN, 800, 300);
  } else {
    Serial.println("RIGHT wins! Press reset to play again.");
    tone(BUZZER_PIN, 1500, 300);
  }
}

void setup() {
  pinMode(LEFT_LED, OUTPUT);
  pinMode(RIGHT_LED, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(RESET_PIN, INPUT_PULLUP);
  Serial.begin(9600);
  lastLeft = analogRead(LEFT_POT);
  lastRight = analogRead(RIGHT_POT);
  startGame();
}

void loop() {
  if (gameOver && digitalRead(RESET_PIN) == LOW) {
    delay(50);
    if (digitalRead(RESET_PIN) == LOW) {
      startGame();
      delay(300);
    }
    return;
  }

  unsigned long now = millis();
  if (now - lastUpdate < LOOP_MS || gameOver) {
    return;
  }
  lastUpdate = now;

  int left = analogRead(LEFT_POT);
  int right = analogRead(RIGHT_POT);
  int leftSpeed = left - lastLeft;
  int rightSpeed = right - lastRight;
  lastLeft = left;
  lastRight = right;
  if (leftSpeed < 0) leftSpeed = -leftSpeed;
  if (rightSpeed < 0) rightSpeed = -rightSpeed;
  if (leftSpeed < NOISE_COUNTS) leftSpeed = 0;
  if (rightSpeed < NOISE_COUNTS) rightSpeed = 0;

  // Turning the right knob pulls right (positive), turning the left knob pulls left (negative).
  rope += (rightSpeed - leftSpeed) * PULL_PER_COUNT;
  rope *= FRICTION;

  if (rope >= WIN_LIMIT) {
    rope = WIN_LIMIT;
    winner(false);
  } else if (rope <= -WIN_LIMIT) {
    rope = -WIN_LIMIT;
    winner(true);
  }

  setRopeLeds();
  if (now - lastPrint >= 200) {
    lastPrint = now;
    printRope();
  }
}
