// Mood light on a Seeed XIAO RP2040. One WS2812 pixel on D2, button on D3 (pull-up).
// Each press moves to the next mood: warm, cool, party, off.
#include <Adafruit_NeoPixel.h>

const int PIXEL_PIN = D2;
const int BUTTON_PIN = D3;
const int MOODS = 4;
Adafruit_NeoPixel pixel(1, PIXEL_PIN, NEO_GRB + NEO_KHZ800);

int mood = 0;
bool lastButton = HIGH;
unsigned long lastChange = 0;
uint16_t partyHue = 0;

void showMood() {
  switch (mood) {
    case 0: pixel.setPixelColor(0, pixel.Color(255, 140, 40)); break;   // warm
    case 1: pixel.setPixelColor(0, pixel.Color(150, 200, 255)); break;  // cool
    case 2: pixel.setPixelColor(0, pixel.ColorHSV(partyHue, 255, 255)); break;
    default: pixel.setPixelColor(0, 0); break;                          // off
  }
  pixel.show();
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pixel.begin();
  pixel.setBrightness(60);
  showMood();
  Serial.begin(115200);
}

void loop() {
  bool b = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && b == LOW) {
    mood = (mood + 1) % MOODS;
    delay(30);
    Serial.print("mood ");
    Serial.println(mood);
    showMood();
  }
  lastButton = b;

  if (mood == 2 && millis() - lastChange >= 500) {   // party cycles the hue
    lastChange = millis();
    partyHue += 4096;
    showMood();
  }
  delay(10);
}
