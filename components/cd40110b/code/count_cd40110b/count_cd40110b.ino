// CD40110B decade up/down counter. CLOCK UP is driven from D2 (rising edges count up).
// CLOCK DOWN, RESET, LATCH ENABLE and TOGGLE ENABLE are tied to GND.
// CARRY (active LOW, pin 10) goes to D3 with a falling-edge interrupt. BORROW and the segments are not wired.
// Expected: after 10 clock pulses the count wraps 9 to 0 and one CARRY pulse is counted.

const int CLK_UP = 2;
const int CARRY_PIN = 3;          // INT1 on the Uno
volatile int carries = 0;

void carryISR() {
  carries++;
}

void setup() {
  pinMode(CLK_UP, OUTPUT);
  digitalWrite(CLK_UP, LOW);
  pinMode(CARRY_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(CARRY_PIN), carryISR, FALLING);
  Serial.begin(9600);
}

void loop() {
  for (int n = 1; n <= 12; n++) {
    digitalWrite(CLK_UP, HIGH);
    delay(10);
    digitalWrite(CLK_UP, LOW);
    delay(10);
    noInterrupts();
    int c = carries;
    interrupts();
    Serial.print("clock pulses: ");
    Serial.print(n);
    Serial.print("  CARRY pulses so far: ");
    Serial.println(c);
  }
  delay(3000);
}
