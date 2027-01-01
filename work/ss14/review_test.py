"""Exercise offline review controls and verify actual Playwright video frames."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
def main():
    errors=[]
    with sync_playwright() as api:
        edge='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
        browser=api.chromium.launch(executable_path=edge,headless=True,args=['--disable-background-networking','--disable-component-update','--no-first-run'])
        page=browser.new_page(viewport=dict(width=1536,height=883),locale='zh-CN')
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:errors.append(r.url[:50]) if r.url.startswith('http') else None)
        page.goto(Path('ss14_review.html').resolve().as_uri()+'#33')
        def ready():
            page.wait_for_function('''()=>film.readyState>=2&&!film.seeking&&film.videoWidth>0&&pending===null&&Math.abs(film.currentTime-labels[index].cam[cam])<.07&&$('game').naturalWidth>0''',timeout=7000)
            page.wait_for_function('()=>film.getVideoPlaybackQuality().totalVideoFrames>0',timeout=3000)
        moving=page.evaluate('()=>!!data.run')
        def motion_ready():
            page.wait_for_function("""()=>roof.readyState>=2&&!roof.seeking&&!roof.hidden&&
                 Math.abs(roof.currentTime-data.run[index])<.085&&roof.getVideoPlaybackQuality().totalVideoFrames>0""",timeout=7000)
        def check_timing():
            page.click('#timingOpen')
            assert page.is_visible('#timingRoom')
            def pick(v):
                page.eval_on_selector('#markShift','(input,v)=>{input.value=v;input.dispatchEvent(new Event("input"))}',v)
            def check(width):
                assert page.evaluate('()=>timingRoom.scrollWidth<=timingRoom.clientWidth+1'),width
            check(1536)
            assert '35.080135 N' in page.inner_text('#timingGps')
            assert '1.4 m' in page.inner_text('#timingReference')
            page.locator('#timingRoom').screenshot(path='ss14_start_plan.png')
            page.click('#photoPlan')
            pick(14)
            assert '对齐' in page.inner_text('#timingReference')
            page.wait_for_timeout(270)
            page.screenshot(path='review_start_mark.png')
            page.click('#resetPlan')
            page.click('#finishPlan')
            assert '35.085956 N' in page.inner_text('#timingGps')
            assert '27.0 m' in page.inner_text('#timingReference')
            pick(-20)
            assert '对齐' in page.inner_text('#timingReference')
            page.wait_for_timeout(170)
            page.screenshot(path='review_ff_mark.png')
            page.click('#resetPlan')
            page.click('#photoPlan')
            page.locator('#timingRoom').screenshot(path='ss14_finish_plan.png')
            page.click('#timingPlan',position={'x':359,'y':165})
            assert int(page.input_value('#markShift'))>0
            page.click('#resetPlan')
            for w in [1366,900,640,430,360]:
                page.set_viewport_size(dict(width=w,height=795))
                check(w)
                if w==430:
                    page.click('#startPlan')
                    page.screenshot(path='review_line_mobile.png')
                    page.click('#finishPlan')
            page.set_viewport_size(dict(width=1536,height=883))
            page.click('#goPlan');ready()
            assert page.evaluate('()=>index')==39
            page.click('#timingOpen')
            assert page.get_attribute('#finishPlan','aria-pressed')=='true'
            page.click('#startPlan');page.click('#goPlan');ready()
            assert page.evaluate('()=>index')==0
            page.select_option('#positions','32');ready()
            print('Start and flying finish plan, aerial, alignment and navigation passed')
        def check_profile():
            page.click('#profileOpen')
            page.wait_for_selector('#profileRoom[open]')
            page.click('#metricToe')
            assert 2575.<float(page.input_value('#metricS'))<2578.
            assert page.evaluate("()=>document.querySelector('#metricLine').innerText.includes(Math.min(...data.profiles.strips.flat().map(p=>p[3])).toFixed(2)+' mm')")
            page.screenshot(path='review_profile.png')
            page.click('#metricTop')
            assert page.evaluate("()=>document.querySelector('#metricLine').innerText.includes(Math.max(...data.profiles.strips.flat().map(p=>p[3])).toFixed(2)+' mm')")
            for label,station in [('South',943),('North',1980),('Exit',1811),('River',1612)]:
                page.click('#metric'+label)
                assert abs(float(page.input_value('#metricS'))-station)<3.,page.input_value('#metricS')
                assert page.is_visible('#riseNote') and 'cm' in page.inner_text('#riseNote')
                page.screenshot(path='review_profile_'+label.lower()+'.png')
            if page.evaluate('()=>!!data.trace'):
                page.click('#traceOpen')
                def trace_ready():
                    page.wait_for_function("""()=>{const v=$('traceVideo'),t=data.trace.cameras[+$('traceSlide').value][+$('traceCamera').value];
                      return v.readyState>=2&&!v.seeking&&v.videoWidth>0&&Math.abs(v.currentTime-t)<.04}""")
                trace_ready()
                assert '-42.9' in page.inner_text('#height3') and '-8.1' in page.inner_text('#height2') and '-40.0' in page.inner_text('#height4')
                page.screenshot(path='review_profile_comparison.png')
                page.click('#traceZero');trace_ready()
                for cam in ('3','5','6','1'):
                    page.select_option('#traceCamera',cam);trace_ready()
                page.click('#traceLow');trace_ready()
                page.set_viewport_size(dict(width=390,height=840))
                assert page.evaluate('()=>profileRoom.scrollWidth<=profileRoom.clientWidth+1')
                page.set_viewport_size(dict(width=1536,height=883))
                page.click('#traceOpen')
            page.select_option('#metricSpan','0')
            page.fill('#metricS','802')
            page.locator('#metricS').blur()
            assert abs(float(page.input_value('#metricS'))-802)<.2
            page.click('#metricHere')
            page.select_option('#metricSpan','120')
            page.click('#metricToe');page.click('#metricWatch')
            ready()
            assert page.evaluate('()=>index')==32
            print('Measured section profiles, crest, toe and reference positions OK')
        def check_pair():
            page.click('#pair')
            def both():
                page.wait_for_function("""()=>{
                    const a=data.cues.onboard.find(r=>r.camera===+$('angle').value);
                    const g=[data.cues.game,...(data.cues.others||[])][+$('virtualAngle').value];
                    return $('simPair').getAttribute('src')===(g.file||'ss14_day_run.mp4')&&
                        [$('refPair'),$('simPair')].every((v,i)=>v.readyState>=2&&
                        !v.seeking&&v.getVideoPlaybackQuality().totalVideoFrames>0&&
                        Math.abs(v.currentTime*60-(+(i?g.start:a.start)+ +$('framePick').value+.25))<.1);
                }""",timeout=8000)
            for cam in [1,3,5,6]:
                page.select_option('#angle',str(cam))
                page.click('#impact')
                both()
                page.click('#incFrame');both()
                assert page.input_value('#framePick')=='1'
                page.click('#decFrame');both()
                assert page.input_value('#framePick')=='0'
                page.click('#refDrop');both()
                assert int(page.input_value('#framePick')) in (7,8)
                if cam==1:page.screenshot(path='review_slope_pair.png')
                page.click('#simDrop');both()
                assert int(page.input_value('#framePick'))==page.evaluate('()=>data.cues.game.gap')
            for model,marker in enumerate(page.evaluate("()=>data.cues.others||[]"),1):
                page.select_option('#virtualAngle',str(model));both()
                for cam in [1,3,5,6]:
                    page.select_option('#angle',str(cam));both()
                    page.click('#impact');both()
                    page.click('#simDrop');both()
                    assert int(page.input_value('#framePick'))==marker['gap']
                page.screenshot(path='review_pair_sim_'+str(model)+'.png')
                instant=(marker['start']+marker['gap'])/60-marker['clip']
                page.click('#showLoad')
                assert page.evaluate('()=>test.tag')==marker['tag']
                assert abs(page.evaluate('()=>test.rows[+range.value][0]')-instant)<.003
                page.wait_for_function('()=>slowmo.readyState>=2&&!slowmo.seeking&&Math.abs(slowmo.currentTime/test.rate-test.clip-test.rows[+range.value][0])<.008')
                page.click('#pair');both()
                assert page.input_value('#virtualAngle')==str(model)
                page.click('#simDrop');both()
            page.click('#moviePlay')
            page.wait_for_function('()=>+$("framePick").value>=17')
            page.click('#moviePlay');both()
            assert page.evaluate("()=>$('refPair').paused&&$('simPair').paused")
            page.click('#swingClose')
            assert page.is_visible('#bounce')
            print('60 fps pairs, frame steps, pitch markers and quarter speed OK',page.evaluate('()=>4*(1+(data.cues.others||[]).length)'))
        def check_drive():
            motion_ready()
            page.click('#play')
            page.wait_for_function('()=>!roof.paused&&film.currentTime>labels[index].cam[cam]+.37',timeout=5000)
            page.click('#play')
            page.wait_for_function('()=>roof.paused&&!roof.seeking&&Math.abs(roadTime-roof.currentTime)<.04')
            page.click('#expand')
            page.wait_for_function('()=>room.readyState>=2&&!room.seeking&&Math.abs(room.currentTime-roadTime)<.04')
            assert page.is_visible('#original')
            page.click('#close')
            page.click('#slope')
            assert page.is_visible('#bounce')
            page.wait_for_function('()=>slowmo.readyState>=2&&!slowmo.seeking&&Math.abs(slowmo.currentTime-test.clip+.42)<.018')
            page.click('#tap')
            assert '前唇' in page.inner_text('#contact')
            page.click('#peakLoad')
            page.wait_for_function('()=>slowmo.readyState>=2&&!slowmo.seeking')
            assert page.evaluate("()=>$('result').innerText.includes(Math.max(...test.rows.map(row=>row[4])).toFixed(1)+' kN')")
            assert page.evaluate("()=>$('result').innerText.includes(test.damage.toFixed(2))")
            page.click('#damageWhen')
            assert page.evaluate('()=>test.onset!=null&&Math.abs(test.rows[+range.value][0]-test.onset)<.001')
            assert '前唇' in page.inner_text('#contact')
            page.click('#peakLoad')
            page.wait_for_function('()=>slowmo.readyState>=2&&!slowmo.seeking')
            page.screenshot(path='review_ramp.png')
            page.click('#slow')
            page.wait_for_function('()=>slowmo.playbackRate===.25&&!slowmo.paused')
            i=int(page.input_value('#sample'))
            page.wait_for_function('i=>+range.value>i+2',arg=i,timeout=3500)
            page.click('#slow')
            assert page.evaluate('()=>slowmo.paused')
            if page.evaluate('()=>!!data.cues'): check_pair()
            for i,kmh,gap in [(1,'80.2','没有'),(2,'98.0','0.130'),(3,'102.3','0.335')]:
                page.select_option('#probe',str(i))
                assert not page.is_visible('#sloframe')
                assert kmh in page.eval_on_selector('#probe','p=>p.selectedOptions[0].textContent')
                assert gap in page.inner_text('#result')
            for k,car in enumerate(page.evaluate('()=>data.tests.map(v=>v.car)')):
                if k<4:continue
                page.select_option('#probe',str(k))
                assert car.split()[0] in page.inner_text('#studyCar')
                if not page.is_disabled('#tap'):
                    page.click('#tap')
                    assert '触地' in page.inner_text('#contact')
                if page.evaluate('()=>test.file!=null'):
                    page.wait_for_function('()=>slowmo.readyState>=2&&!slowmo.seeking&&Math.abs(slowmo.currentTime/test.rate-test.clip-test.rows[+range.value][0])<.01')
                    page.screenshot(path='review_side_'+str(k)+'.png')
                    if page.evaluate('()=>data.cues?.others?.some(q=>q.tag===test.tag)'):
                        page.click('#pair')
                        assert page.evaluate("()=>data.cues.others[+$('virtualAngle').value-1].tag===test.tag")
                        page.click('#swingClose')
                    page.click('#slow')
                    page.wait_for_function("()=>!slowmo.paused&&slowmo.playbackRate===1&&test.rows[+range.value][0]>.25")
                    page.click('#slow')
            page.select_option('#probe','0')
            page.wait_for_function('()=>slowmo.readyState>=2&&!slowmo.seeking&&Math.abs(slowmo.currentTime-test.clip+.42)<.018')
            print('Vehicle cases checked',page.evaluate('()=>data.tests.length'))
            page.click('#jumpToe')
            ready()
            assert page.evaluate('()=>index')==32
            page.select_option('#view','still')
            page.click('#expand')
            assert page.is_visible('#large') and not page.is_visible('#original')
            page.click('#close')
            page.select_option('#view','drive')
            motion_ready()
            print('Movie sync, full screen, static views and four ramp tests OK')
        ready()
        if moving: motion_ready()
        page.wait_for_timeout(260)
        page.screenshot(path='review_site.png',full_page=True)
        if page.evaluate('()=>!!data.timing'):check_timing()
        if 'SS14_CHECK_LINE' in os.environ:
            assert not errors,errors
            browser.close()
            return
        if page.evaluate('()=>!!data.profiles'):check_profile()
        if moving: check_drive()
        elif page.evaluate('()=>!!data.tests'):
            assert not page.is_visible('#roof') and page.is_visible('#game')
            assert page.evaluate('()=>!roof.hasAttribute("src")')
            page.click('#slope')
            for k in range(page.evaluate('()=>data.tests.length')):
                page.select_option('#probe',str(k))
                assert page.evaluate("()=>test.clip===null&&test.tag.endsWith('revision')")
                page.click('#peakLoad')
                assert page.evaluate("()=>$('result').innerText.includes(Math.max(...test.rows.map(row=>row[4])).toFixed(1)+' kN')")
                if not page.is_disabled('#tap'):
                    page.click('#tap')
                    assert '触地' in page.inner_text('#contact')
            page.click('#endProbe')
            print('Current surface test data checked without replay',page.evaluate('()=>data.tests.map(t=>t.tag)'))
        assert page.locator('#camera option').count()==10
        assert page.evaluate('()=>data.night.length===42&&data.images.length===42')
        page.select_option('#view','night')
        page.evaluate("()=>$('game').decode()")
        assert page.get_attribute('#game','data-shot')=='night32'
        page.click('#expand')
        assert '夜间' in page.inner_text('#bigtitle')
        page.click('#close')
        page.select_option('#view','drive' if moving else 'still')
        for i in range(10):
            page.select_option('#camera',str(i))
            ready()
            if moving: motion_ready()
            assert page.evaluate('()=>index')==32
            print('Camera',i,page.eval_on_selector('#film','v=>[v.currentTime,v.videoWidth,v.videoHeight,v.getVideoPlaybackQuality().totalVideoFrames]'))
            page.click('#next');ready();page.click('#prev');ready()
        page.click('#play');page.wait_for_function('()=>film.currentTime>labels[index].cam[cam]+.32')
        page.click('#play')
        page.click('#back')
        page.click('#reset');ready()
        if page.evaluate('()=>data.ortho.length'):
            page.click('#aerial')
            assert page.is_visible('#mapcredit')
            page.click('#mapopen')
            assert page.is_visible('#maproom')
            page.click('#plus')
            page.wait_for_timeout(350)
            page.hover('#map')
            page.mouse.wheel(0,-90)
            page.wait_for_timeout(170)
            assert page.evaluate('()=>box[2]<240')
            page.screenshot(path='review_ortho.png')
            page.click('#transparency')
            assert not page.is_visible('#mainlines')
            page.click('#pavement')
            page.click('#rows')
            page.click('#lampSwitch')
            assert page.locator('#lampLayer [data-kind]').count()==111
            assert page.locator('#lampLayer [data-kind=swan]').count()==22
            assert page.locator('#lampLayer [data-kind=portable]').count()==18
            assert page.locator('#lampLayer [data-kind=arch]').count()==24
            assert page.locator('#lampLayer [data-kind=tunnel]').count()==12
            assert page.is_visible('#lampKey')
            page.screenshot(path='review_lights.png')
            page.click('#below')
            assert not page.is_visible('#lampLayer [data-elevation=deck]')
            assert page.is_visible('#pavedArea') and page.is_visible('#waterRows')
            assert not page.is_visible('#pavedArea [data-elevation="deck"]')
            page.screenshot(path='review_surface.png')
            page.click('#transparency')
            page.click('#mapclose')
            page.wait_for_function('()=>!mapRoom.open&&guide.parentNode===homeParent')
            page.click('#aerial')
            page.click('#home')
        page.click('#plus');page.click('#home')
        page.click('#locate')
        assert page.is_visible('#photos')
        if page.evaluate("()=>data.field?.length"):
            for which in ['Day','Tele','Pair','Phone','Wide','Lawn','Pier'][:page.evaluate('()=>data.field.length')]:
                page.click('#field'+which)
                page.evaluate("()=>Promise.all([$('fieldPhoto').decode(),$('fieldGame').decode()])")
                page.click('#fieldHalf')
                page.screenshot(path='review_photos'+('' if which=='Day' else '_'+which.lower())+'.png')
                page.click('#gameOnly')
                assert page.input_value('#fieldCut')=='0'
                page.click('#realOnly')
                assert page.input_value('#fieldCut')=='100'
                page.click('#fieldHalf')
                page.focus('#fieldCut')
                page.keyboard.press('ArrowRight')
                assert page.input_value('#fieldCut')=='51'
            page.set_viewport_size(dict(width=415,height=822))
            assert page.evaluate('()=>photos.scrollWidth<=photos.clientWidth+1')
            page.screenshot(path='review_photos_mobile.png')
            page.set_viewport_size(dict(width=1536,height=883))
            print('Photo wipes, both lenses, endpoints, keyboard and mobile width passed')
        page.click('#dismiss')
        page.select_option('#camera','1');ready()
        for k,sec in [(3,62),(6,92)]:
            page.click('#locate')
            page.click('#photos nav button:nth-child('+str(k)+')')
            page.wait_for_function('sec=>!film.seeking&&Math.abs(film.currentTime-sec)<.03',arg=sec,timeout=5000)
            if moving:page.wait_for_function('()=>!roof.seeking&&Math.abs(roof.currentTime-roadTime)<.09',timeout=5000)
        page.click('#locate')
        page.click('#photos nav button:nth-child(2)');ready()
        assert page.evaluate('()=>index')==9
        page.click('#locate');page.click('#dismiss')
        assert not page.is_visible('#photos')
        page.select_option('#positions','21');ready()
        page.click('#expand');assert page.is_visible('#zoom');page.click('#close')
        page.keyboard.press('ArrowRight');ready();assert page.evaluate('()=>index')==22
        page.click('#sections button:last-child');ready();assert page.evaluate('()=>index')==35
        page.select_option('#positions','41');page.select_option('#camera','3');ready()
        if moving: motion_ready()
        assert page.is_disabled('#next')
        page.set_viewport_size(dict(width=1366,height=768))
        page.select_option('#positions','36');ready()
        page.screenshot(path='review_laptop.png',full_page=True)
        for width in [1920,1366,1024,900,430,360]:
            page.set_viewport_size(dict(width=width,height=850))
            sz=page.evaluate('()=>[document.body.scrollWidth, document.body.scrollHeight]')
            assert sz[0]<=width+1,(width,sz)
            if width==430:page.screenshot(path='review_mobile.png',full_page=True)
            if moving and width in (360,900):
                page.click('#slope')
                assert page.evaluate('()=>bounce.scrollWidth<=bounce.clientWidth+1')
                page.click('#pair')
                assert page.evaluate('()=>swing.scrollWidth<=swing.clientWidth+1')
                page.click('#swingClose')
                page.click('#endProbe')
        print('All tests passed; no network or script errors' if not errors else errors)
        browser.close()
        assert not errors
if __name__=='__main__':main()
