"""onsemi / Fairchild FQP13N06L (FQP13N06L Rev C1), TO-220. Units: mm. Pins left to right G D S (front view, leads down); the metal tab is the drain."""
import kit, fam
kit.start()
fam.to220(["G", "D", "S"], 'FQP13N06L')
kit.export()
