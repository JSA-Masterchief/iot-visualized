// Two-button MP3 jukebox: play/pause on D6, next track on D7, volume from a pot on A0.
// Wiring: DFPlayer P1 -> 5V, P7 -> GND_1, P2 (RX) -> D11 through 1 kOhm, P3 (TX) -> D10, speaker -> P8 and P6
//         play button leg 1a -> D6, skip button leg 1a -> D7, both diagonal legs 2b -> GND_1
//         volume pot CCW -> GND_1, CW -> 5V, WIPER -> A0
// Libraries: "DFRobotDFPlayerMini"  (SoftwareSerial ships with the IDE)

#include <SoftwareSerial.h>
#include <DFRobotDFPlayerMini.h>

SoftwareSerial mySerial(10, 11);
DFRobotDFPlayerMini player;
const int PLAY_BUTTON = 6;
const int SKIP_BUTTON = 7;
const int TRACKS = 3;                   // 001.mp3 to 003.mp3 in folder 01
int track = 1;
bool loaded = false;                    // has a track been started yet
bool playing = false;
int lastVolume = -1;

void setup() {
  Serial.begin(9600);
  mySerial.begin(9600);
  pinMode(PLAY_BUTTON, INPUT_PULLUP);
  pinMode(SKIP_BUTTON, INPUT_PULLUP);
  if (!player.begin(mySerial)) {
    Serial.println("DFPlayer not found: check wiring and the SD card");
    while (true) {}
  }
}

bool pressed(int pin) {
  if (digitalRead(pin) == LOW) {
    delay(30);                          // debounce
    if (digitalRead(pin) == LOW) {
      while (digitalRead(pin) == LOW) {}
      return true;
    }
  }
  return false;
}

void loop() {
  int volume = map(analogRead(A0), 0, 1023, 0, 30);
  if (volume != lastVolume) {
    player.volume(volume);
    lastVolume = volume;
  }

  if (pressed(PLAY_BUTTON)) {
    if (!loaded) {
      player.playFolder(1, track);
      loaded = true;
      playing = true;
    } else if (playing) {
      player.pause();
      playing = false;
    } else {
      player.start();
      playing = true;
    }
    Serial.println(playing ? "playing" : "paused");
  }

  if (pressed(SKIP_BUTTON)) {
    track = track % TRACKS + 1;         // 1, 2, 3, then back to 1
    player.playFolder(1, track);
    loaded = true;
    playing = true;
    Serial.print("track ");
    Serial.println(track);
  }
  delay(20);
}
