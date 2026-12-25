// CD4073B triple 3-input AND. Inputs A, B, C on D2, D3, D4 feed J (pin 9), read on A0.
// Input D on D5 with E and F tied HIGH makes K = D (pin 6), read on A1.
// G, H and I are tied LOW. L (pin 10) is not wired.

const int A_PIN = 2;
const int B_PIN = 3;
const int C_PIN = 4;
const int D_PIN = 5;
const int J_PIN = A0;
const int K_PIN = A1;

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(C_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(J_PIN, INPUT);
  pinMode(K_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 8; n++) {
    digitalWrite(A_PIN, n & 1);
    digitalWrite(B_PIN, (n >> 1) & 1);
    digitalWrite(C_PIN, (n >> 2) & 1);
    digitalWrite(D_PIN, HIGH);
    delay(5);
    Serial.print("ABC=");
    Serial.print(n);
    Serial.print("  J=");
    Serial.print(digitalRead(J_PIN));
    Serial.print("  K(D=1)=");
    Serial.print(digitalRead(K_PIN));
    digitalWrite(D_PIN, LOW);
    delay(5);
    Serial.print("  K(D=0)=");
    Serial.println(digitalRead(K_PIN));
    delay(300);
  }
  delay(2000);
}
