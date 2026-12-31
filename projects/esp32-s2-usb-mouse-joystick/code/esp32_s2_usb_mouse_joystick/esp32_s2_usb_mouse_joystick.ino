// Joystick mouse on an ESP32-S2: the stick moves the pointer, its press switch clicks.
// Wiring: X_S to GPIO1, Y_S to GPIO2, Z_DATA (switch) to GPIO3. The stick's VCC pins go to 3V3, GND pins to GND.
#include "USB.h"
#include "USBHIDMouse.h"

USBHIDMouse Mouse;

const int X_PIN = 1;
const int Y_PIN = 2;
const int CLICK_PIN = 3;
const int DEAD_ZONE = 120;     // ADC counts around the centre that count as 'not moved'
const int SPEED_DIV = 400;     // bigger number = slower pointer

int centerX = 2048;
int centerY = 2048;
bool clicked = false;

void setup() {
  pinMode(CLICK_PIN, INPUT_PULLUP);   // press pulls the line LOW
  analogReadResolution(12);
  long sx = 0, sy = 0;
  for (int i = 0; i < 32; i++) {       // average 32 readings while the stick rests
    sx += analogRead(X_PIN);
    sy += analogRead(Y_PIN);
    delay(5);
  }
  centerX = sx / 32;
  centerY = sy / 32;
  Mouse.begin();
  USB.begin();
}

void loop() {
  int dx = analogRead(X_PIN) - centerX;
  int dy = analogRead(Y_PIN) - centerY;
  int mx = 0, my = 0;
  if (abs(dx) > DEAD_ZONE) mx = dx / SPEED_DIV;
  if (abs(dy) > DEAD_ZONE) my = dy / SPEED_DIV;
  if (mx != 0 || my != 0) Mouse.move(mx, my);

  bool pressed = digitalRead(CLICK_PIN) == LOW;
  if (pressed && !clicked) Mouse.press(MOUSE_LEFT);
  if (!pressed && clicked) Mouse.release(MOUSE_LEFT);
  clicked = pressed;

  delay(15);
}
