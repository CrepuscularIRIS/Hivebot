    def _one(self, lines, prefix, after=-1):
        # 以 prefix 开头的那一行的行号（after 之后只能有一行）
        hit = [k for k, l in enumerate(lines) if k > after and l.lstrip().startswith(prefix)]
        self.assertEqual(len(hit), 1, (prefix, hit))
        return hit[0]

    def test_r3_tells_a_broken_page_from_a_row_or_a_dropdown_that_is_not_there(self):
        # 第 37 轮复核（存活的变异）：库函数 page_wait_eval 把「没等到」（1）和「探针出错」分开还不够，调用处也要分开。
        # 这里把调用处那两处读原样抽出来，用假的 page_wait_eval 喂结果：
        #   探针出错（自己退出 1，库函数回 125；超时退出 3；连不上、no page 退出 2）→ 说「页面出错」；
        #   没等到（1）→ 才说「找不到」；读到了 → 往下点。
        sites = (('XYR="$(page_wait_eval 15', "else $P xy $XYR >/dev/null",
                  "R3 FAIL: 读 Team 页时页面出错：", "R3 FAIL: 设置窗的 Team 页上找不到名字是「Recorder-A」的成员 Bot"),
                 ('XYB="$(page_wait_eval 15', "else $P xy $XYB >/dev/null",
                  "R3 FAIL: 读 Bot 详情时页面出错：", "R3 FAIL: Bot 详情里找不到 Agent preset 下拉"))
        lines = FOOT.read_text(encoding="utf-8").split("\n")
        for start, end, broken, missing in sites:
            i = self._one(lines, start)
            j = self._one(lines, end, i)
            block = "\n".join(lines[i:j])
            for rc, out, want in ((125, "", broken), (3, "", broken), (2, "", broken), (1, "", missing), (0, "417 265", "CLICKED")):
                body = ('FAIL=0; BOT=Recorder-A; WANT=\'""\'; XYERR="$(mktemp)"; P=true\n'
                        'page_wait_eval() { printf \'%s\\n\' "$FAKE_OUT"; return "$FAKE_RC"; }\n'
                        + block + '\n  else echo CLICKED; fi\necho "FAIL=$FAIL"')
                got = run_bash(body, "r3-call-site", env={"FAKE_RC": str(rc), "FAKE_OUT": out})
                self.assertEqual(got.returncode, 0, (start, rc, got.stderr))
                got_lines = got.stdout.splitlines()
                self.assertTrue(got_lines[0].startswith(want), (start, rc, got_lines, got.stderr))
                self.assertEqual(got_lines[-1], "FAIL=0" if want == "CLICKED" else "FAIL=1", (start, rc, got_lines))

    def test_r3_tells_a_broken_page_from_options_that_were_not_read(self):
        # 第三处读（下拉的选项）不经 page_wait_eval，直接问探针：探针出错（退出 1、2、3）要说「页面出错」，不能说成选项里没有我们的预设
        lines = FOOT.read_text(encoding="utf-8").split("\n")
        i = self._one(lines, 'R3="$($P eval')
        j = self._one(lines, 'case "$R3" in', i)
        self.assertEqual(lines[j + 1].strip(), "fi", "读到 case 那一行之后就是这个 if 的 fi")
        block = "\n".join(lines[i:j + 2])
        d = Path(tempfile.mkdtemp(prefix="r3-options-"))
        self.addCleanup(shutil.rmtree, d, True)
        probe = d / "probe"
        probe.write_text('#!/usr/bin/env bash\n[ "$1" = shot ] && { printf x > "$2"; exit 0; }\nprintf \'%s\\n\' "$FAKE_OUT"; exit "$FAKE_RC"\n',
                         encoding="utf-8")
        probe.chmod(0o755)
        broken = "R3 FAIL: 读下拉选项时页面出错："
        cases = ((3, "", broken), (2, "", broken), (1, "", broken),
                 (0, '{"options":["Creator mode","PTC mode"],"hasOurs":false}', "R3 OK: Bot 的预设下拉里没有插件的预设"),
                 (0, '{"options":["dsh-superagent"],"hasOurs":true}', "R3 FAIL"))
        for rc, out, want in cases:
            body = 'FAIL=0; SHOTS="$1"; XYERR="$(mktemp)"\n' + block + '\necho "FAIL=$FAIL"'
            got = run_bash(body, "r3-options", str(d), env={"FAKE_RC": str(rc), "FAKE_OUT": out, "P": str(probe)})
            self.assertEqual(got.returncode, 0, (rc, out, got.stderr))
            got_lines = got.stdout.splitlines()
            if want == broken:
                self.assertTrue(got_lines[0].startswith(want), (rc, out, got_lines, got.stderr))
            else:
                self.assertEqual([l for l in got_lines if l.startswith(("R3 OK", "R3 FAIL"))], [want], (rc, out, got_lines, got.stderr))
            self.assertEqual(got_lines[-1], "FAIL=0" if want.startswith("R3 OK") else "FAIL=1", (rc, out, got_lines))
