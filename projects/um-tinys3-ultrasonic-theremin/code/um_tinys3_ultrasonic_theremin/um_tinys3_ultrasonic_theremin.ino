// Ultrasonic theremin on a TinyS3 (Unexpected Maker).
// Grove ultrasonic ranger SIG on IO1, octave pot wiper on IO2, buzzer IO4, play LED IO5 (through 220 Ohm),
// mute button IO6 to GND, OLED on I2C (SDA IO8, SCL IO9).
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SIG_PIN = 1;
const int POT_PIN = 2;
const int BUZZ_PIN = 4;
const int LED_PIN = 5;
const int MUTE_PIN = 6;
const int SDA_PIN = 8;
const int SCL_PIN = 9;

// C major scale, one octave: C D E F G A B C (frequencies in Hz).
const int NOTES[8] = {262, 294, 330, 349, 392, 440, 494, 523};
const char *NAMES[8] = {"C", "D", "E", "F", "G", "A", "B", "C"};

Adafruit_SSD1306 display(128, 32, &Wire, -1);
bool muted = false;
bool lastMute = HIGH;
int lastNote = -1;

long readCm() {                    // one-wire ultrasonic: short trigger pulse, then time the echo
  pinMode(SIG_PIN, OUTPUT);
  digitalWrite(SIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(SIG_PIN, HIGH);
  delayMicroseconds(5);
  digitalWrite(SIG_PIN, LOW);
  pinMode(SIG_PIN, INPUT);
  long us = pulseIn(SIG_PIN, HIGH, 25000);
  if (us == 0) return -1;
  return us / 58;
}

int octaveShift() {                // pot picks octave 0, 1 or 2
  int raw = analogRead(POT_PIN);
  return constrain(raw * 3 / 4096, 0, 2);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(MUTE_PIN, INPUT_PULLUP);
  analogReadResolution(12);
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  bool mute = digitalRead(MUTE_PIN);
  if (lastMute == HIGH && mute == LOW) {
    muted = !muted;
    delay(30);
  }
  lastMute = mute;

  long cm = readCm();
  int oct = octaveShift();
  int note = -1;
  if (cm > 0 && cm < 80) {
    note = map(cm, 5, 80, 7, 0);       // closer = higher note
    note = constrain(note, 0, 7);
  }

  if (note >= 0 && !muted) {
    int freq = NOTES[note] * (1 << oct);
    tone(BUZZ_PIN, freq);
    digitalWrite(LED_PIN, HIGH);
  } else {
    noTone(BUZZ_PIN);
    digitalWrite(LED_PIN, LOW);
  }

  if (note != lastNote) {
    lastNote = note;
    display.clearDisplay();
    display.setTextSize(2);
    display.setCursor(0, 4);
    if (note >= 0) display.print(NAMES[note]); else display.print("--");
    display.setTextSize(1);
    display.setCursor(40, 6);
    display.print("octave "); display.print(oct + 3);
    display.setCursor(40, 18);
    display.print(cm > 0 ? cm : 0); display.print(" cm");
    display.setCursor(0, 24);
    display.print(muted ? "muted" : "playing");
    display.display();
  }
  delay(40);
}
