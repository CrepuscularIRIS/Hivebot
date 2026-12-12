#!/usr/bin/env python3
import io
R = '/tmp/bot-wt/r40/'
def patch(rel, pairs):
    p = R + rel
    s = io.open(p, encoding='utf-8').read()
    for o, n in pairs:
        assert s.count(o) == 1, (rel, s.count(o), o[:60])
        s = s.replace(o, n)
    io.open(p, 'w', encoding='utf-8').write(s)
    print('patched', rel, len(pairs))
patch('scripts/lib/clone-source.sh', [
 (r'''#     （查询串、片段）的，返回 1——这种报错不收；都没有返回 0。读不到文件也返回 1（宁可少收一句排错的话，不把令牌写进输出）。
''', r'''#     （查询串、片段）的，返回 1——这种报错不收；都没有返回 0。读不到文件、不是普通文件、grep 自己出错，也都返回 1
#     （宁可少收一句排错的话，不把令牌写进输出；只读审查指出：以前 grep 出错时取反会当成「没有」）。
'''),
 (r'''clone_stderr_safe() {   # clone_stderr_safe <收着 git clone 报错的文件>：报错里没有不该写的地址返回 0；有，或者读不到，返回 1
  [ -r "$1" ] || return 1
  ! grep -qE '://[^[:space:]]*@|://[^[:space:]]*[?#]' "$1"
}
''', r'''clone_stderr_safe() {   # clone_stderr_safe <收着 git clone 报错的文件>：报错里没有不该写的地址返回 0；有、读不到、不是普通文件，返回 1
  [ -f "$1" ] && [ -r "$1" ] || return 1
  grep -qE '://[^[:space:]]*@|://[^[:space:]]*[?#]' "$1" && return 1
  [ "$?" = 1 ]      # 走到这里 $? 是 grep 的退出码：1 是没有匹配（安全），2 是 grep 自己出错（不安全）
}
'''),
])
patch('work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-lib.sh', [
 ('或者里面没有 clone_kind / clone_failed_note 函数（输出里怎么称呼 clone 的地址）。',
  '或者里面没有 clone_kind / clone_failed_note / clone_stderr_safe 函数（输出里怎么称呼 clone 的地址；clone 失败时报错收不收）。'),
])
