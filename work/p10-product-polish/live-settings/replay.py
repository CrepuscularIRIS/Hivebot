"""Local shortcut, teaching and input isolation on two disposable displays."""
from pathlib import Path
import sys
import re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'inbox'))
from inbox import api, checked, click, cu, expect, h


def setting(p, before, after):
    if not p.locator('.hv-launch').is_visible():
        click(p,p.get_by_text('Computer',exact=True).first)
    click(p,p.locator('.hv-links').get_by_role('button',name='Control',exact=True))
    shortcut=p.get_by_label('Point & ask shortcut',exact=True)
    expect(shortcut).to_contain_text(before)
    click(p,shortcut)
    click(p,p.locator('.bt-menu-label').filter(has_text=after).last)
    expect(shortcut).to_contain_text(after)
    h.shot(p,'settings' if after=='Alt+P' else 'off')
    h.close(p)


def open_desk(p):
    if not p.locator('.hv-launch').is_visible():
        click(p,p.get_by_text('Computer',exact=True).first)
    click(p,p.locator('.hv-launch'))
    screen=p.locator('.hv-screen')
    expect(screen).to_be_visible()
    screen.focus()
    return screen


def first(p,root):
    lead=api(p,'state',since=0)['bots'][0]['id']
    api(p,'update-bot',id=lead,name='Lead',model=h.MODEL)
    setting(p,'Off','Alt+P')
    field=p.locator('.dsb-composer textarea')
    field.fill('My existing draft')
    field.press('Alt+p')
    expect(field).to_have_value('My existing draft')
    expect(p.locator('.hv-live')).to_have_count(0)
    field.press('Control+a')
    assert field.evaluate('(e)=>e.selectionEnd-e.selectionStart')==len('My existing draft')
    screen=open_desk(p)
    point=p.get_by_role('button',name='Point & ask',exact=True)
    expect(point).to_have_attribute('aria-keyshortcuts','Alt+P')
    screen.press('Alt+p')
    expect(screen).to_have_attribute('data-point','true')
    h.shot(p,'point')
    screen.press('Escape')
    expect(screen).to_have_attribute('data-point','false')
    assert not list(root.glob('Screen-*.png'))
    print('PASS composer unchanged, shortcut starts annotation, Escape cancels without a file')
    click(p,p.locator('.hv-live .hv-primary'))
    expect(p.locator('.hv-lamp')).to_have_text('You control')
    p.locator('.hv-send input').press('Alt+p')
    expect(screen).to_have_attribute('data-point','false')
    screen.press('Alt+p')
    expect(screen).to_have_attribute('data-point','true')
    screen.press('Shift+Escape')
    expect(p.locator('.hv-lamp')).to_have_text('View only')
    expect(screen).to_have_attribute('data-point','false')
    assert not list(root.glob('Screen-*.png'))
    print('PASS annotation ignores text entry and retains Shift+Escape to release')
    screen.press('Alt+p')
    expect(screen).to_have_attribute('data-point','true')
    click(p,screen)
    expect(screen).to_have_count(0)
    expect(field).to_have_value(re.compile('red circle'))
    assert field.input_value().startswith('My existing draft\n\nLook at the red circle')
    thumb=p.locator('.dsb-attach-rail .dsb-attach-thumb-btn img')
    expect(thumb).to_have_count(1)
    expect(thumb).to_have_attribute('alt',re.compile(r'^Screen-[a-f0-9]{8}\.png$'))
    expect(p.locator('.dsb-attach-prog,.dsb-attach-retry')).to_have_count(0)
    assert len(list(root.glob('Screen-*.png')))==1
    expect(p.locator('[data-bt-message-role=prompt]')).to_have_count(0)
    h.shot(p,'draft')
    print('PASS one marked screen and preserved composer, no prompt submitted')


def again(p,root):
    screen=open_desk(p)
    screen.press('Alt+p')
    expect(screen).to_have_attribute('data-point','true')
    screen.press('Escape')
    expect(screen).to_have_attribute('data-point','false')
    click(p,p.locator('.hv-live .hv-x'))
    setting(p,'Alt+P','Off')
    screen=open_desk(p)
    screen.press('Alt+p')
    expect(screen).to_have_attribute('data-point','false')
    expect(p.locator('.hv-live [aria-keyshortcuts="Alt+P"]')).to_have_count(0)
    assert len(list(root.glob('Screen-*.png')))==1
    print('PASS same preference after restart, disabled shortcut stays inactive')


cu.exercise=checked(first)
cu.restart=checked(again)
cu.main()
