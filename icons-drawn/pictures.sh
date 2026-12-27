# pictures.sh: sh pictures.sh [enamel paper town wash]: writes a folder for each, needs Chrome and cwebp
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; T=$(mktemp -d); U="file://$(python3 -c 'import urllib.parse,os;print(urllib.parse.quote(os.getcwd()))')/pictures.html"
for f in ${@:-enamel paper town wash}; do mkdir -p $f; for a in 0 20 40 60; do "$C" --headless=new --user-data-dir="$T/c" --allow-file-access-from-files --virtual-time-budget=300000 --dump-dom "$U?f=$f&a=$a&z=$((a+20))" 2>/dev/null > "$T/o.txt"
python3 - "$T" $f <<'P'
import sys,base64,subprocess
t,f=sys.argv[1:]
for l in open(t+'/o.txt'):
    p=l.split()
    if len(p)==3 and p[2].startswith('data:image/png'):
        open(t+'/p.png','wb').write(base64.b64decode(p[2].split(',')[1])); subprocess.run(['cwebp','-quiet','-q','88','-alpha_q','100','-m','6',t+'/p.png','-o',f'{f}/{p[0]}.webp'],check=True)
        if f!='paper' and int(p[1]): print(f,p[0],'touches the border at',p[1],'dots')
P
done; done; rm -r "$T"
