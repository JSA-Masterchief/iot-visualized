"""onsemi BZX79C2V4RL series (BZX79C2V4RL/D), CASE 299 DO-35. Units: mm. DO-35 glass body about 4 x 2 mm (onsemi CASE 299: 3.05-5.08 mm long); lead spacing 10 mm and lead
diameter are approximate. Glass colour is a stylised amber."""
import kit
kit.start()
P = kit.palette()
Z = 1.2
kit.axial("body", 4.0, 1.0, 10.0, Z, kit.mat("glass", (0.8, 0.5, 0.2), 0, .2), P["tin"], 0.25)
kit.band("band", 1.5, 1.02, 0.55, Z, kit.mat("band", (0.02, 0.02, 0.02), 0.3, .45))
kit.part_anchor("band", 1.5, 0, Z + 1.6)
kit.part_anchor("die", -0.4, 0, Z + 1.6)
kit.pin_anchor("A", -5.0, 0, -6.0)
kit.pin_anchor("K", 5.0, 0, -6.0)
kit.export()
