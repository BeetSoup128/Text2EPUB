from pathlib import Path
from urllib3 import PoolManager
import re,os,base64

import tqdm

class ImageHandler:
    def __init__(self,pm:PoolManager,ImgUrl:str):
        print(f"Loading {ImgUrl}")
        self.P = pm
        self.ImgUrl = ImgUrl
        self.Data:str|None = None
    def GetImgTag(self) -> str:
        if self.Data == None:
            r = self.P.request("GET",self.ImgUrl)
            if r.status != 200:
                return "Error"
            self.Data = base64.b64encode(r.data).decode('utf-8')
        MIMETyp = "image/jpeg" if self.ImgUrl.endswith(('jpg','jpeg','JPG')) else "image/png"
        return f'<img src="data:{MIMETyp};base64,{self.Data}" alt="InlineImage">'
def InvoKeImages(iStrLS:list[str]):
    p8m = PoolManager(8)
    ImgTagExp = re.compile(r'<img[^>]*?src\s*=\s*["\']?([^"\'\s>]+)')
    for l in iStrLS:
        Mat=ImgTagExp.match(l.strip())
        if Mat:
            yield ImageHandler(p8m,Mat.group(1))
        else:
            yield l


if __name__ == "__main__":
    resultls:list[str] = []
    for f in os.listdir("."):
        if f.endswith(".txt"):
            with open(f,'r',encoding='utf-8') as g:
                for r in tqdm.tqdm(InvoKeImages(g.readlines())):
                    if isinstance(r,ImageHandler):
                        resultls.append( r.GetImgTag().rstrip() )
                    else:
                        resultls.append( r.rstrip() )
            Path(f"ImgResult-{f}").write_text('\n'.join(resultls),encoding='utf-8')
                
            