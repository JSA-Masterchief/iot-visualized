"""BTA16 triac, TO-220AB (insulated tab). Units: mm. TO-220 outline and lead spacing from the KiCad TO-220-3 footprint."""
import kit, fam
kit.start()
fam.to220(['A1', 'A2', 'G'], 'BTA16')
kit.export()
