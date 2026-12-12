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
 (r'''#     用户名和令牌 git 自己会去掉）。地址本来就可以写的那几种，失败时 git 的报错照收，排错要靠它。
''', r'''#     用户名和令牌 git 自己会去掉）。地址本来就可以写的那几种，失败时 git 的报错照收，排错要靠它（收之前先问 clone_stderr_safe）。
#   clone_stderr_safe <收着 git clone 报错的文件>
#     第 40 轮，K-085：服务器把不带令牌的地址重定向到带令牌的地址之后又失败，git 的报错里带着重定向后的地址（第 39 轮 K-079 实测过它的近亲：
#     地址本身带令牌时，报错两行都带）。clone 失败时先问它：报错里同一串非空白字符里，:// 后面有 @（用户名或令牌）、或者有 ? 或 #
#     （查询串、片段）的，返回 1——这种报错不收；都没有返回 0。读不到文件也返回 1（宁可少收一句排错的话，不把令牌写进输出）。
#     路径段里带令牌的地址看不出来，不在这一条里。
'''),
 (r'''clone_failed_note() {   # clone_failed_note <git clone 的退出码> <clone_kind 打印的那句话>
  printf 'git clone 失败（rc=%s）。它的报错不收：里面会带着 clone 的地址（clone 来源：%s）\n' "$1" "$2"
}
''', r'''clone_failed_note() {   # clone_failed_note <git clone 的退出码> <clone_kind 打印的那句话>
  printf 'git clone 失败（rc=%s）。它的报错不收：里面会带着 clone 的地址（clone 来源：%s）\n' "$1" "$2"
}
clone_stderr_safe() {   # clone_stderr_safe <收着 git clone 报错的文件>：报错里没有不该写的地址返回 0；有，或者读不到，返回 1
  [ -r "$1" ] || return 1
  ! grep -qE '://[^[:space:]]*@|://[^[:space:]]*[?#]' "$1"
}
'''),
])
patch('work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh', [
 (r'''[ "$rc" = 0 ] || [ "$CLONE_KIND" = "$AC1_CLONE_URL" ] || clone_failed_note "$rc" "$CLONE_KIND" > "$STEPS/00-clone.txt"''',
  r'''[ "$rc" = 0 ] || { [ "$CLONE_KIND" = "$AC1_CLONE_URL" ] && clone_stderr_safe "$STEPS/00-clone.txt"; } || clone_failed_note "$rc" "$CLONE_KIND" > "$STEPS/00-clone.txt"'''),
 (r'''clone 失败时 git 的报错里带着地址：地址不进输出的那几种，不收它的报错，改收一句。
''', r'''clone 失败时 git 的报错里带着地址：地址不进输出的那几种，不收它的报错，改收一句；
#       地址本来可以写、可报错里出现了带着用户名、令牌、查询串或片段的地址（服务器把它重定向过去的，K-085），也不收。
'''),
])
patch('work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-lib.sh', [
 (r'''declare -F clone_kind >/dev/null && declare -F clone_failed_note >/dev/null || {''',
  r'''declare -F clone_kind >/dev/null && declare -F clone_failed_note >/dev/null && declare -F clone_stderr_safe >/dev/null || {'''),
])
patch('scripts/demo/demo-run.sh', [
 (r'''[ "$rc" = 0 ] || [ "$CLONE_KIND" = "$DEMO_CLONE_URL" ] || clone_failed_note "$rc" "$CLONE_KIND" > "$STEPS/00-clone.txt"''',
  r'''[ "$rc" = 0 ] || { [ "$CLONE_KIND" = "$DEMO_CLONE_URL" ] && clone_stderr_safe "$STEPS/00-clone.txt"; } || clone_failed_note "$rc" "$CLONE_KIND" > "$STEPS/00-clone.txt"'''),
 (r'''#   clone 失败而地址不进输出时，不收 git 的报错（里面带着地址），改收一句。
''', r'''#   clone 失败而地址不进输出时，不收 git 的报错（里面带着地址），改收一句；地址可以写、可报错里出现了带着用户名、令牌、查询串或片段的地址
#   （服务器把它重定向过去的，K-085），也不收。
'''),
])
