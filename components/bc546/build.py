"""onsemi BC546 / BC547 / BC548 amplifier transistor, TO-92 (BC546/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['C', 'B', 'E'], 'BC546')
kit.export()
