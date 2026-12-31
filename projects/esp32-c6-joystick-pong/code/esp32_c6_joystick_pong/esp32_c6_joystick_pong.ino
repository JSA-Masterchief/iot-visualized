// Pong on an ESP32-C6: joystick X on GPIO2, Y on GPIO3, press on GPIO0 (to GND through its switch),
// start/pause button GPIO1 to GND, buzzer GPIO11, hit LED GPIO19, OLED on I2C (SDA GPIO22, SCL GPIO23).
#include <Wire.h>
#include <Preferences.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int X_PIN = 2;
const int Y_PIN = 3;
const int PRESS_PIN = 0;
const int START_PIN = 1;
const int BUZZ_PIN = 11;
const int HIT_LED = 19;
const int SDA_PIN = 22;
const int SCL_PIN = 23;
const int W = 128, H = 32;
const int PADDLE_W = 24;

enum State { TITLE, PLAY, PAUSED, OVER };
State state = TITLE;

Adafruit_SSD1306 display(W, H, &Wire, -1);
Preferences prefs;
float ballX, ballY, ballDX, ballDY;
int paddleX = (W - PADDLE_W) / 2;
int score = 0, lives = 3, best = 0;
int centreX = 2048, centreY = 2048;
bool lastStart = HIGH;
unsigned long lastFrame = 0;

void beep(int freq, int ms) { tone(BUZZ_PIN, freq, ms); }

void resetBall() {
  ballX = W / 2;
  ballY = H / 2;
  ballDX = (random(2) ? 1.2 : -1.2);
  ballDY = -1.0;
}

void newGame() {
  score = 0;
  lives = 3;
  paddleX = (W - PADDLE_W) / 2;
  resetBall();
  state = PLAY;
}

void saveBest() {
  if (score > best) {
    best = score;
    prefs.putInt("best", best);
  }
}

void stepBall() {
  ballX += ballDX;
  ballY += ballDY;
  if (ballX < 0) { ballX = 0; ballDX = -ballDX; }             // left wall
  if (ballX > W - 2) { ballX = W - 2; ballDX = -ballDX; }     // right wall
  if (ballY < 0) { ballY = 0; ballDY = -ballDY; }             // top wall
  if (ballY >= H - 4 && ballDY > 0) {                          // paddle line
    if (ballX + 2 >= paddleX && ballX <= paddleX + PADDLE_W) {
      ballDY = -fabs(ballDY) - 0.05;                           // bounce up, a little faster each time
      ballDX += (ballX - (paddleX + PADDLE_W / 2)) * 0.05;     // hit near the edge steers the ball
      score++;
      digitalWrite(HIT_LED, HIGH);
      beep(1400, 30);
    } else if (ballY > H) {                                    // missed
      lives--;
      beep(200, 200);
      if (lives <= 0) {
        saveBest();
        state = OVER;
      } else {
        resetBall();
      }
    }
  }
  if (ballDX > 2.2) ballDX = 2.2;
  if (ballDX < -2.2) ballDX = -2.2;
}

void drawTitle() {
  display.clearDisplay();
  display.setTextSize(2);
  display.setCursor(20, 0);
  display.print("PONG");
  display.setTextSize(1);
  display.setCursor(0, 24);
  display.print("best "); display.print(best);
  display.print("  press to start");
  display.display();
}

void drawGame() {
  display.clearDisplay();
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(score);
  display.setCursor(W - 30, 0);
  display.print("L"); display.print(lives);
  display.fillCircle((int)ballX, (int)ballY, 2, SSD1306_WHITE);
  display.fillRect(paddleX, H - 3, PADDLE_W, 3, SSD1306_WHITE);
  if (state == PAUSED) { display.setCursor(50, 12); display.print("PAUSE"); }
  display.display();
}

void drawOver() {
  display.clearDisplay();
  display.setCursor(10, 0);
  display.print("GAME OVER  ");
  display.print(score);
  display.setCursor(0, 16);
  display.print("best "); display.print(best);
  display.print("  stick down");
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(PRESS_PIN, INPUT_PULLUP);
  pinMode(START_PIN, INPUT_PULLUP);
  pinMode(HIT_LED, OUTPUT);
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
  analogReadResolution(12);
  long sx = 0, sy = 0;
  for (int i = 0; i < 16; i++) { sx += analogRead(X_PIN); sy += analogRead(Y_PIN); delay(5); }
  centreX = sx / 16;
  centreY = sy / 16;
  randomSeed(analogRead(X_PIN) + micros());
  prefs.begin("pong", false);
  best = prefs.getInt("best", 0);
  drawTitle();
}

void loop() {
  bool start = digitalRead(START_PIN);
  bool press = digitalRead(PRESS_PIN) == LOW;
  if (lastStart == HIGH && start == LOW) {                 // start / pause button
    if (state == TITLE || state == OVER) newGame();
    else if (state == PLAY) state = PAUSED;
    else if (state == PAUSED) state = PLAY;
    delay(40);
  }
  lastStart = start;
  if (state == OVER && press) {                              // stick press restarts
    newGame();
  }

  int dx = analogRead(X_PIN) - centreX;
  if (abs(dx) > 150) paddleX += dx / 300;
  paddleX = constrain(paddleX, 0, W - PADDLE_W);

  if (millis() - lastFrame >= 30) {
    lastFrame = millis();
    digitalWrite(HIT_LED, LOW);
    if (state == PLAY) stepBall();
    if (state == TITLE) drawTitle();
    else if (state == OVER) drawOver();
    else drawGame();
  }
  delay(5);
}
