// LED brightness with an EC11 rotary encoder on a Pico. Phase A on GP12, phase B on
// GP13, common C to GND. The LED on GP15 uses PWM 0 to 255.
const int ENC_A = 12;
const int ENC_B = 13;
const int LED_PIN = 15;
const int STEP = 8;

int brightness = 128;
int lastA = HIGH;

void setup() {
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  analogWriteRange(255);
  analogWrite(LED_PIN, brightness);
  lastA = digitalRead(ENC_A);
  Serial.begin(115200);
}

void loop() {
  int a = digitalRead(ENC_A);
  if (a != lastA && a == LOW) {                 // falling edge on A: one click
    bool forward = digitalRead(ENC_B) != LOW;   // B high on this edge means clockwise
    brightness += forward ? STEP : -STEP;
    brightness = constrain(brightness, 0, 255);
    analogWrite(LED_PIN, brightness);
    Serial.println(brightness);
    delay(3);                                   // simple debounce
  }
  lastA = a;
}
