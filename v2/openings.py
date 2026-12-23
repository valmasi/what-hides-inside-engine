"""Compare two silent, text-free camera paths at four times in the first second."""
from pathlib import Path
from play import picture, HERE
from PIL import Image
import sys

def render():
    if any((HERE.parent/p).exists() for p in ['PAUSE','prism/PAUSE']):sys.exit('Paused')
    out=Path(sys.argv[1]).resolve()
    if out.is_relative_to(HERE.parent) or out.exists():sys.exit('Use new private output outside checkout')
    sheet=Image.new('RGB',(1600,960))
    for j in range(2):
        for k,n in enumerate((0,8,16,29)):
            tile=picture(n,'B',True,j).crop((0,120,1080,1416)).resize((400,480))
            sheet.paste(tile,(k*400,j*480))
    sheet.save(out,quality=95)

if __name__=='__main__':render()
