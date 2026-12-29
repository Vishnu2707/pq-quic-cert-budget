"""Check the typeset manuscript, including citation destinations and table output."""
from pathlib import Path
import fitz,subprocess as sp,re
doc=fitz.open('tex/main.pdf')
t='\n'.join(p.get_text() for p in doc)
aux=Path('tex/main.aux').read_text()
src=Path('tex/references.tex').read_text()
keys=re.findall(r'\\bibitem\{([^}]+)\}',src)
assert len(keys)==len(set(keys))==25
assert re.findall(r'\\bibcite\{([^}]+)\}',aux)==keys
assert set(keys)==set(','.join(re.findall(r'\\citation\{([^}]+)\}',aux)).split(','))
assert not re.search(r'warning:|warning \(|Overfull|Underfull|Missing character:',Path('tex/main.log').read_text(),re.I)
assert not re.search(r'—|AUTHOR TO CONFIRM|\?\?|Checks for a deployment trial',t)
for v in ['Vishnu Ajith','vishnu@quentangle.com','H1.','H2.','H3.','H4.','21.51','8.76','34.42','22.44','339','346','925','10.1145/3839338.3857246','Data Availability Statement','no external funding','no conflicts of interest']:
 assert v in t,v
assert all('Vishnu Ajith' not in p.get_text() for p in list(doc)[1:])
assert 'References' in doc[-1].get_text()
checks={'draftid':'https://datatracker.ietf.org/doc/html/','arx':'https://arxiv.org/abs/','paperdoi':'https://doi.org/','url':''}
links={item.get('uri') for page in doc for item in page.get_links()}
ids=re.findall(r'\\(draftid|paperdoi|arx|url)\{([^}]+)\}',src+Path('tex/availability.tex').read_text())
for cmd,item in ids:
 assert any(item in line for line in t.splitlines()),item
 assert checks[cmd]+item in links,item
fonts=sp.check_output(['pdffonts','tex/main.pdf'],text=True).splitlines()[2:]
assert all(re.search(r'\byes\s+(?:yes|no)\s+(?:yes|no)\s+\d+\s+\d+\s*$',line) and 'Type 3' not in line for line in fonts)
out=Path('work/pages');out.mkdir(exist_ok=True,parents=True)
for p in doc:
 assert len(p.get_text())>500
 assert all(p.rect.contains(fitz.Rect(w[:4])) for w in p.get_text('words'))
 p.get_pixmap(matrix=fitz.Matrix(2,2)).save(str(out/f'{p.number+1:02}.png'))
print(len(doc),'pages,',len(fonts),'embedded font resources,',len(keys),'cited entries,',len(ids),'unbroken identifiers with matching URI targets. No external link availability is inferred.')
