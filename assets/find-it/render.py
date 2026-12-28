import sys,subprocess,base64
from playwright.sync_api import sync_playwright
e=int(sys.argv[1]);mode=sys.argv[2];g=int(sys.argv[3])
with sync_playwright() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']);pg=b.new_page(viewport={'width':1080,'height':1920});err=[];pg.on('pageerror',lambda x:err.append(str(x)))
    pg.goto(f'file:///home/claude/evelyn/v.html?e={e}&g={g}');pg.evaluate("Promise.all(['L','Y','J'].map(f=>document.fonts.load('40px '+f)))");pg.wait_for_function('im.complete&&im.naturalWidth')
    if mode=='test':
        ts=[.1,.35,.6,.95,1.2,1.5,1.9,8,3+g*.45+1.5,g-1,g+3.15,g+4.1,g+5,g+6,g+6.95,g+7.9,g+9.6,g+12]
        for i,t in enumerate(ts): pg.evaluate(f'seek({t})');pg.screenshot(path=f't{e}_{i:02}.png')
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f't{e}_%02d.png','-vf','scale=400:-1,tile=9x2','-frames:v','1',f'test{e}.png'],check=True);print(err)
    else:
        n=round(pg.evaluate('DUR')*30);f=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p',f'tmp{e}_{g}.mp4'],stdin=subprocess.PIPE)
        for i in range(n): pg.evaluate(f'seek({i/30})');f.stdin.write(pg.screenshot(type='jpeg',quality=92))
        f.stdin.close();assert f.wait()==0;subprocess.run(['mv',f'tmp{e}_{g}.mp4',f'silent{e}_{g}.mp4']);print('done',n,err)
