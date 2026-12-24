"""Batch: a 32.768 kHz SMD tuning-fork crystal. Size and terminal layout are read from the Abracon ABS07 mechanical drawing."""
from common import S, pin, part, emit, UNO


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


# ------------------------------------------------------------------ 32.768 kHz SMD crystal (ABS07)
mk("crystal-32k768-smd", "32.768 kHz SMD crystal (ABS07)", "basic",
   "A tiny 3.2 x 1.5 mm tuning-fork crystal that ticks at exactly 32,768 Hz: the clock for real-time-clock chips and low-power timers.",
   '''
   """Abracon ABS07 32.768 kHz SMD tuning-fork crystal. Units: mm. Body 3.2 x 1.5 mm and 0.9 mm maximum height, with the
   end terminals and the two-terminal layout from the Abracon mechanical drawing. Pad sizes shown are from the drawing."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 3.2, 1.5, 0.9, 0, 0, 0.2, kit.mat("can", (0.78, 0.78, 0.8), 1, .3), 0.1)
   kit.box("pad_1", 0.6, 1.3, 0.2, -1.3, 0, 0.0, P["tin"])
   kit.box("pad_2", 0.6, 1.3, 0.2, 1.3, 0, 0.0, P["tin"])
   kit.part_anchor("body", 0, 0, 1.1)
   kit.pin_anchor("T1", -1.3, 0, -0.6)
   kit.pin_anchor("T2", 1.3, 0, -0.6)
   kit.export()
   ''',
   [pin("T1", "Terminal 1", "lead", "One end of the quartz. The two terminals are identical: a crystal has no polarity.", ["pad 1"]),
    pin("T2", "Terminal 2", "lead", "The other end. Wire it to the matching clock input of the chip, with its load capacitors to ground.", ["pad 2"])],
   [part("body", "Tuning-fork crystal", "A tuning-fork quartz sealed in a ceramic package: it flexes at 32,768 Hz when driven.")],
   [["Frequency", "32.768 kHz"], ["Package", "SMD 3.2 x 1.5 x 0.9 mm (ABS07, 0.9 mm max height)"], ["Terminals", "2 (no polarity)"]],
   ["It is a 32 kHz clock for RTC chips and low-power timers. The Uno has no 32 kHz crystal pins; it cannot run its main clock from this part.",
    "The tiny size is hard to solder by hand: use solder paste or hot air, and keep the iron tip off the ceramic body.",
    "The load capacitors listed for the chip's crystal (not this part's number) set the accuracy; check the chip's datasheet."],
   [S("Abracon ABS07 32.768 kHz SMD crystal datasheet (PDF)", "https://abracon.com/Resonators/ABS07.pdf",
      "3.2 x 1.5 x 0.9 mm body, two terminals, land pattern, 32.768 kHz")],
   "Body size, terminal layout and the 0.9 mm maximum height are from the Abracon drawing; the pad lengths are the drawing's values.",
   "Time check", "xtal32k_note", """
   // This part is wired to a real-time-clock chip (for example a DS3231 or PCF8523 crystal input), not to the Uno.
   // This sketch just prints elapsed seconds from millis() so you can compare the clock later.

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     Serial.print("seconds: ");
     Serial.println(millis() / 1000);
     delay(1000);
   }
   """, camera=(24, 18, 34))

print("discrete_4 batch written")
