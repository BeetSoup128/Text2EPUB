import os,sys,re
from typing import Callable
from pathlib import Path
def allC2N(numstr:str) -> int:
    numstr = numstr.replace("俩","二")
    NL="一二三四五六七八九"
    ML=[ "十百千" , "万亿兆" ]
    NumDict={'':0,'零':0, '〇':0, '一':1, '二':2, '两':2, '三':3, '四':4, '五':5, '六':6, '七':7, '八':8, '九':9, '十':10, '百':100, '千':1000, '万':10000, '亿':100000000, '兆':1000000000000}
    if len(numstr)==1:
        return NumDict[numstr]
    if len(numstr)==2:
        if numstr[0]=="十" and numstr[1] in NL:
            return 10+NumDict[numstr[1]]
    for ml1 in ML[1]:
        numstr=numstr.replace(ml1,' '+ml1+' ')
    numList = numstr.split()
    reply = [0,0]
    def fourC2N(numstr):
        NumDicts={'':'','零':'','':'〇', '一':'1', '二':'2', '两':'2', '三':'3', '四':'4', '五':'5', '六':'6', '七':'7', '八':'8', '九':'9', '十':'*10+', '百':'*100+', '千':'*1000+'}
        final=''
        for n in numstr:
            final += str(NumDicts[n])
        if final[-1] == '+':
            return eval(final[:-1])
        return eval(final)
    for s in numList:
        if s in ML[1]:
            if reply[1] == 0:
                reply = [reply[0]*NumDict[s] , 0]
            else:
                reply=[reply[1]*NumDict[s] , 0]
        else:
            try:
                reply[1]=fourC2N(s)
            except:
                return 1
    return reply[0]+reply[1]

unum = re.compile(r"^\D*(\d+)\D*")
cnum = re.compile("[^〇零一两二三四五六七八九十百千万亿兆]*([〇零一两二三四五六七八九十百千万亿兆]+)")
Pattls : list[tuple[re.Pattern[str],Callable[[str],int]]] = [(unum,int,),(cnum,allC2N,)]

def GetNumber(iMatStr:re.Match[str] | str) -> int:
    if isinstance(iMatStr,re.Match):
        if isinstance(iMatStr.group(1),str):
            iStr: str = iMatStr.group(1)
        else:
            iStr = iMatStr.group()
    else:
        iStr = iMatStr
    global Pattls
    for pat, exe in Pattls:
        if res:=pat.match(iStr):
            return exe(res.group(1).strip())
    return 2147483647

def GetIdx(iFrom:str) -> int:
    kwds = "零〇一两俩二三四五六七八九十百千万亿壹贰叁肆伍陆柒捌玖拾佰陌仟阡"
    kwdmap = {"〇":"零","壹":"一","贰":"二","两":"二","俩":"二","叁":"三","肆":"四",
        "伍":"五","陆":"六","柒":"七","捌":"八","玖":"九","拾":"十","佰":"百","陌":"百","仟":"千","阡":"千"}
    FMTword = ""
    for word in iFrom:
        assert word in list(kwdmap.keys()),f"Error: Unsupport word `{word}`"
        FMTword+=kwdmap[word]
    #### Begin
    ValueNums = "一二三四五六七八九".split("")
    SubMtPlyNums = "十百千".split("")
    MultPlyNums = ["万","亿","万亿"]
    MultParts = []
    cachedParts = FMTword
    for kwd in MultPlyNums[::-1]:
        res = cachedParts.split(kwd,1)
        if len(res) == 2:
            MultParts.append(res[0])
            cachedParts = res[1]
    for MulP in MultParts:
        assert MulP != "",f"Error: Unsupport word `{MulP}`" 
    return 0   

def CkChapter(p:list[str],SplitBy:str) -> list[str]:
    mcr = re.compile(SplitBy)
    lines:list[re.Match[str]] = []
    for l in p:
        if tmp:=mcr.match(l):
            lines.append(tmp)
    numls = [ GetNumber(_.group(1)) for _ in lines]
    result:list[str] = []
    for i in range(len(numls)):
        if numls[i] == 0 or numls[i] == 1:
            continue
        if numls[i] - numls[i-1] == 1:
            continue
        result.append(lines[i-1].group(0).strip())
    return result




def ReChapter(p:str,SplitBy:str,Optional:None|Callable[[int,re.Match[str]],str]=None):
    Source = Path(p)
    if Source.exists():
        final = Source.read_text('utf-8').splitlines(True)
    else:
        raise Exception("NoFileFound")
    CpBy = re.compile(SplitBy)
    result = []
    chapidx = 0
    if Optional is None:
        for l in final:
            if CpBy.match(l):
                result.append(f"Chap{chapidx:04d}>{l.strip()}<\r\n")
                chapidx += 1
            else:
                result.append(l)
        return result
    print("Using user function")
    for l in final:
        if targ:=CpBy.match(l):
            result.append(Optional(chapidx,targ))
            chapidx += 1
        else:
            result.append(l)
    target = Source.with_stem( Source.stem + '_r')
    print(f"Auto Saving Towards:{target}")
    target.write_text(''.join(result),'utf-8')
class rmder:
    def __init__(self):
        self.r :set[str] = set()
        self.idx:int = 0
    def __call__(self, idx:int,rgp:re.Match[str]) -> str:
        ChapName =rgp.group(1).strip()
        SectName =rgp.group(2).strip()
        retval = ''
        if ChapName not in self.r:
            self.r.add(ChapName)
            self.idx=0
            retval+= f"VOL:: {ChapName}\n"
        self.idx+=1
        return retval+f"Chap{self.idx}.{SectName}\n"
class reint:
    def __init__(self):
        pass
    def __call__(self, idx:int,rgp:re.Match[str]) -> str:
        chapname = rgp.group(1).strip()
        if isinstance(chapname,str):
            return f"Chap{idx+1:06d}>{chapname}<\r\n"
        raise Exception("Error")
def AutoCheck(path:str='.',SplitBy:str=r"^第([零一二三四五六七八九十百千万0123456789 ]+)章(.*)") -> bool:
    for f in os.listdir(path):
        if f.endswith(".txt"):
            with open(f,'r',encoding='utf-8') as g:
                res = CkChapter(g.readlines(),SplitBy)
                for r in res:
                    print(r)
            return True
        else:
            continue
    return True
if __name__ == '__main__':
    AutoCheck()
    exit(0)
    ReChapter(
        "原来我不是主角吗？.txt",
        r"^(.+) : (.+)",
        rmder()
    )
    