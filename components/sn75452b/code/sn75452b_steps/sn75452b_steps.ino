// SN75452B dual peripheral NAND driver: step the four input combinations on channel 1.
// Wiring: 1A -> D2, 1B -> D3, VCC -> 5V, GND -> GND.
// The output is open collector: 1Y is pulled LOW (driver ON) when NOT (1A AND 1B) is true, i.e. the inputs are not both high.
// Optional: an LED from 5V (through 220 Ohm) to 1Y lights when the driver is on.

const int IN_A = 2;
const int IN_B = 3;

void setup() {
  Serial.begin(9600);
  pinMode(IN_A, OUTPUT);
  pinMode(IN_B, OUTPUT);
}

void loop() {
  for (int v = 0; v < 4; v++) {
    int a = (v >> 1) & 1;
    int b = v & 1;
    digitalWrite(IN_A, a);
    digitalWrite(IN_B, b);
    bool on = !(a && b);
    Serial.print("1A=");
    Serial.print(a);
    Serial.print(" 1B=");
    Serial.print(b);
    Serial.print(" -> driver should be ");
    Serial.println(on ? "ON (1Y pulled LOW)" : "OFF (1Y released)");
    delay(1500);
  }
  Serial.println();
}
