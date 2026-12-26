// Debugger test sketch: globals of every kind, a helper function, a loop.
int counter = 0;
long big = 100000L;
float temp = 21.5;
byte level = 3;
volatile bool armed = true;
volatile char label[8] = "uno";
volatile int readings[4] = {1, 2, 3, 4};
struct Pt { int x; byte y; };
Pt pt = {7, 9};
volatile unsigned long ticks = 0;

void bump() {
  counter++;
  ticks += 10;
}

void setup() {
  pinMode(13, OUTPUT);
}

void loop() {
  bump();
  temp += 0.5;
  level++;
  readings[counter & 3] = counter;
  pt.x++;
  big += counter;
  armed = big & 1;
  label[1] = 'a' + (level & 7);
  readings[counter & 3] += readings[1];
  digitalWrite(13, armed);
  delay(20);
}
