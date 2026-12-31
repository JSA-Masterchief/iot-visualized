// Seat log on a Raspberry Pi Pico (arduino-pico core).
// Pressure strip analog on GP26, DS3231 and OLED on I2C0 (GP4 SDA, GP5 SCL), buzzer GP15,
// LED GP14, button GP16 to GND (internal pull-up).

#include <Wire.h>
#include <RTClib.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int PIN_PAD = 26;
const int PIN_BUZZ = 15;
const int SEAT_LED_PIN = 14;
const int PIN_BTN = 16;

const int SIT_LEVEL = 1800;       // raw ADC (0 to 4095) above this means someone is sitting
const int STAND_LEVEL = 1500;     // below this the seat is empty (hysteresis)
const unsigned long LONG_SIT_S = 120;
const int LOG_SIZE = 8;

struct Session {
  uint32_t startUnix;
  uint32_t lengthS;
};

RTC_DS3231 rtc;
Adafruit_SSD1306 display(128, 64, &Wire, -1);

Session logBook[LOG_SIZE];
int logCount = 0;          // how many sessions are stored (up to LOG_SIZE)
int logNext = 0;           // where the next session goes (ring buffer)
int viewIndex = 0;         // 0 = live or last session, 1 = one before, and so on

bool seated = false;
uint32_t seatStartUnix = 0;
unsigned long seatStartMs = 0;
bool lastBtn = HIGH;
unsigned long lastDrawMs = 0;
bool buzzOn = false;
unsigned long lastToggleMs = 0;

void stampTime(uint32_t unixTime, char *out) {
  DateTime t(unixTime);
  sprintf(out, "%02d:%02d", t.hour(), t.minute());
}

void startSitting() {
  seated = true;
  seatStartUnix = rtc.now().unixtime();
  seatStartMs = millis();
  digitalWrite(SEAT_LED_PIN, HIGH);
}

void endSitting() {
  seated = false;
  digitalWrite(SEAT_LED_PIN, LOW);
  digitalWrite(PIN_BUZZ, LOW);
  logBook[logNext].startUnix = seatStartUnix;
  logBook[logNext].lengthS = (millis() - seatStartMs) / 1000;
  logNext = (logNext + 1) % LOG_SIZE;
  if (logCount < LOG_SIZE) logCount++;
  viewIndex = 0;
}

void updateSeat() {
  int raw = analogRead(PIN_PAD);
  if (!seated && raw >= SIT_LEVEL) {
    startSitting();
  } else if (seated && raw <= STAND_LEVEL) {
    endSitting();
  }
}

void checkButton() {
  bool now = digitalRead(PIN_BTN);
  if (lastBtn == HIGH && now == LOW) {
    viewIndex++;
    if (viewIndex >= logCount) viewIndex = 0;
  }
  lastBtn = now;
}

void buzzer() {
  if (!seated) return;
  if ((millis() - seatStartMs) / 1000 < LONG_SIT_S) return;
  if (millis() - lastToggleMs > 400) {
    lastToggleMs = millis();
    buzzOn = !buzzOn;
    digitalWrite(PIN_BUZZ, buzzOn ? HIGH : LOW);
  }
}

// Index into the ring buffer for the view: 0 is the newest session.
int sessionSlot(int back) {
  return (logNext - 1 - back + LOG_SIZE * 2) % LOG_SIZE;
}

void drawScreen() {
  char line[24];
  char when[8];
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);

  if (seated) {
    display.setCursor(0, 0);
    display.print("SITTING since ");
    stampTime(seatStartUnix, when);
    display.print(when);
    display.setCursor(0, 16);
    display.setTextSize(2);
    display.print((millis() - seatStartMs) / 1000);
    display.print(" s");
  } else if (logCount == 0) {
    display.setCursor(0, 0);
    display.print("STANDING");
    display.setCursor(0, 16);
    display.print("no sessions yet");
  } else {
    Session s = logBook[sessionSlot(viewIndex)];
    display.setCursor(0, 0);
    sprintf(line, "log %d of %d", viewIndex + 1, logCount);
    display.print(line);
    display.setCursor(0, 14);
    stampTime(s.startUnix, when);
    display.print("start ");
    display.print(when);
    display.setCursor(0, 30);
    display.print("length ");
    display.print(s.lengthS);
    display.print(" s");
  }
  display.display();
}

void setup() {
  pinMode(PIN_BUZZ, OUTPUT);
  pinMode(SEAT_LED_PIN, OUTPUT);
  pinMode(PIN_BTN, INPUT_PULLUP);
  digitalWrite(PIN_BUZZ, LOW);
  digitalWrite(SEAT_LED_PIN, LOW);

  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();

  if (!rtc.begin()) {
    while (true) {
      // DS3231 not found: check GP4, GP5 and 3V3
    }
  }
  if (rtc.lostPower()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));   // sets the clock from this computer's time
  }

  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) {
      // OLED not found at 0x3C: check its address and wires
    }
  }
  display.clearDisplay();
  display.display();
}

void loop() {
  updateSeat();
  checkButton();
  buzzer();
  if (millis() - lastDrawMs > 250) {
    lastDrawMs = millis();
    drawScreen();
  }
  delay(10);
}
