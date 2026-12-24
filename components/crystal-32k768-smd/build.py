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
