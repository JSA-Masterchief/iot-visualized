// RGB colour cycle on the UNO R4 Minima.
// Common-cathode RGB LED: red on D9, green on D10, blue on D11 (all PWM),
// each through its own 470 Ohm resistor. The cathode goes to GND.
// A PWM value of 255 lights a channel fully, 0 turns it off.

const uint8_t RED_PIN = 9;
const uint8_t GREEN_PIN = 10;
const uint8_t BLUE_PIN = 11;

// Bench setting: red needs less voltage than green or blue, so scale it down
// until white looks white. Change this number and upload again.
const int RED_SCALE = 255;

const int COLOURS[][3] = {
  {255, 0, 0},     // red
  {0, 255, 0},     // green
  {0, 0, 255},     // blue
  {255, 255, 0},   // yellow
  {0, 255, 255},   // cyan
  {255, 0, 255},   // magenta
  {255, 255, 255}, // white
};
const int COLOUR_COUNT = sizeof(COLOURS) / sizeof(COLOURS[0]);
const uint32_t HOLD_MS = 1000;

void setColour(int r, int g, int b) {
  analogWrite(RED_PIN, (long)r * RED_SCALE / 255);
  analogWrite(GREEN_PIN, g);
  analogWrite(BLUE_PIN, b);
}

void setup() {
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  analogWriteResolution(8);
  Serial.begin(115200);
}

void loop() {
  for (int i = 0; i < COLOUR_COUNT; i++) {
    setColour(COLOURS[i][0], COLOURS[i][1], COLOURS[i][2]);
    Serial.print("colour ");
    Serial.println(i);
    delay(HOLD_MS);
  }
}
