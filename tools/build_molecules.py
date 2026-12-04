"""Build offline 2-D molecular depictions from verified SMILES. RDKit is build-only."""
from pathlib import Path
import json,cairosvg
from rdkit import Chem
from rdkit.Chem import rdDepictor, rdMolDescriptors
from rdkit.Chem.Draw import rdMolDraw2D
root=Path(__file__).resolve().parents[1]
records={
 'parent':('COC(=O)[C@H](C1=CC=CC=C1Cl)N2CCC3=C(C2)C=CS3','C16H16ClNO2S','https://pubchem.ncbi.nlm.nih.gov/compound/60606'),
 'intermediate':('COC(=O)[C@H](C1=CC=CC=C1Cl)N2CCC3C(=CC(=O)S3)C2','C16H16ClNO3S','https://pubchem.ncbi.nlm.nih.gov/compound/56848893'),
 'active':(r'COC(=O)[C@H](c1ccccc1Cl)N1CCC(/C(=C\C(=O)O)/C1)S','C16H18ClNO4S','https://www.guidetopharmacology.org/GRAC/LigandDisplayForward?ligandId=1772')}
assets={}
for key,(smiles,formula,source) in records.items():
 m=Chem.MolFromSmiles(smiles);assert m is not None
 assert rdMolDescriptors.CalcMolFormula(m)==formula,(key,rdMolDescriptors.CalcMolFormula(m))
 rdDepictor.Compute2DCoords(m)
 d=rdMolDraw2D.MolDraw2DSVG(360,240);o=d.drawOptions();o.clearBackground=False;o.bondLineWidth=2.8;o.padding=.06;o.setAtomPalette({6:(.91,.95,.95),7:(.54,.76,1),8:(1,.56,.52),16:(1,.79,.38),17:(.5,.92,.65),1:(.91,.95,.95)})
 d.DrawMolecule(m);d.FinishDrawing();svg=d.GetDrawingText();out=root/'lab/assets/visual';out.mkdir(exist_ok=True);cairosvg.svg2png(bytestring=svg.encode(),write_to=str(out/f'{key}.png'),output_width=540,output_height=360);assets[key]={'src':f'/visual/{key}.png','formula':formula,'source':source,'smiles':smiles}
(root/'lab/web/molecules.js').write_text('const Molecules = '+json.dumps(assets,separators=(',',':'))+';\n')
print('3 structures generated; formulas verified.')
