"""BC557 PNP transistor, TO-92. Units: mm. TO-92 lead spacing (1.27 mm) and body from the KiCad TO-92 footprint."""
import kit, fam
kit.start()
fam.to92(['C', 'B', 'E'], 'BC557')
kit.export()
