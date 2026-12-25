"""Same Sky CMI-1295-0585T magnetic buzzer indicator, 12 mm diameter, pins on a 7.6 mm pitch. Units: mm.
Body diameter 12 mm and height 9.5 mm, and the 7.6 mm pin spacing, from the Same Sky mechanical drawing (date 09/11/2024).
The +/- pin positions are from the drawing's top view. The 5.5 mm pin length is read from the side view; the pin end
is drawn at the PCB plane."""
import kit
kit.start()
P = kit.palette()
blk = kit.mat("buzzer_pbt", (0.03, 0.03, 0.035), 0, .5)
kit.cyl("body", 6.0, 9.5, 0, 0, 5.5, blk, 48)
kit.cyl("top_cap", 5.6, 0.4, 0, 0, 15.0, kit.mat("buzzer_top", (0.06, 0.06, 0.07), 0, .4), 48)
for y, nm in ((3.8, "PLUS"), (-3.8, "MINUS")):
    kit.cyl(f"pin_{nm}", 0.3, 5.5, 0, y, 0, P["tin"], 16)
    kit.pin_anchor(nm, 0, y, -0.5)
kit.part_anchor("body", 0, 0, 10.0)
kit.part_anchor("coil", 0, 0, 5.5)
kit.export()
