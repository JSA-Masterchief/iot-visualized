"""TI DRV5023 digital Hall switch, TO-92 (LPG) package. Units: mm. TO-92 lead spacing (1.27 mm) and body from the KiCad TO-92 footprint."""
import kit, fam
kit.start()
fam.to92(['VCC', 'GND', 'OUT'], 'DRV5023')
kit.export()
