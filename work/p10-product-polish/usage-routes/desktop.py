"""Exercise real usage.sqlite aggregation and the compiled settings page with fixture calls."""
from pathlib import Path
import sys
import subprocess

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'windows-local'))
import navigation_test


def seed(app,home):
    binary=app/'resources/primary-runtime/dependencies/node/bin/node'
    subprocess.run([binary,Path(__file__).with_name('seed.mjs'),app,home],check=True)


def exercise(page,output):
    page.set_default_timeout(7500)
    page.wait_for_timeout(900)
    skip=page.locator('.bt-tour-layer').get_by_text('跳过',exact=True)
    page.add_locator_handler(skip,lambda:skip.click())
    page.locator('.bt-account').first.click()
    page.locator('.bt-menu').get_by_text('设置',exact=True).click()
    page.locator('.bt-settings-nav').get_by_text('用量',exact=True).click()
    filters=page.locator('.hv-usage')
    def totals(calls,tokens):
        page.locator(f'.hv-usage[data-calls="{calls}"][data-tokens="{tokens}"]').wait_for()
        page.wait_for_timeout(680)
        stats=page.locator('.bt-us-stat-value')
        assert stats.last.inner_text().strip()==str(calls),stats.all_inner_texts()
        if tokens<1000:
            assert stats.first.inner_text().startswith(str(tokens)),stats.all_inner_texts()
        assert filters.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        print('PASS calls',calls,'tokens',tokens)
    def pick(index,term):
        filters.locator('.bt-sel').nth(index).click()
        page.locator('[role=option]').filter(has_text=term).first.click()
        page.wait_for_timeout(260)
    def capture(name):
        page.locator('.bt-us').evaluate('e=>e.scrollIntoView({block:"start"})')
        page.wait_for_timeout(300)
        rect=page.locator('.bt-us').bounding_box()
        rect['height']=min(rect['height'],page.viewport_size['height']-rect['y']-28 if page.viewport_size else 530,530)
        page.screenshot(path=output/(name+'.png'),clip=rect)
    totals(9,900)
    capture('overview')
    pick(0,'Expert')
    totals(5,500)
    pick(1,'team-m4')
    totals(2,200)
    capture('direct')
    pick(1,'opencode-go')
    totals(3,300)
    capture('alternate')
    filters.get_by_text('今天',exact=True).click()
    totals(0,0)
    filters.get_by_text('全部时间',exact=True).click()
    totals(3,300)
    filters.get_by_text('清除筛选',exact=True).click()
    totals(11,1150)
    pick(1,'team-m4')
    totals(3,300)
    pick(0,'Lead')
    totals(1,100)
    filters.get_by_text('今天',exact=True).click()
    totals(0,0)
    filters.get_by_text('清除筛选',exact=True).click()
    totals(2,200)
    print('PASS joint filters, duplicate models across providers, date boundaries, empty and reset')


if __name__=='__main__':
    navigation_test.main(exercise_ui=exercise,prepare_home=seed)
