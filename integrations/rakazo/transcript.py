"""Preserve native DS-Bot controls, virtual list and scroll caches."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(ui, change):
    shutil.copy(HERE / 'transcript.mjs', ui / 'transcript.mjs')
    base = "import { call } from '../../../ds-bot/src/client/api.js'"
    upstream = "import * as readScroll from '../../../ds-bot/src/client/upstream/transcript-scroll.mjs'\n"
    client = ui.parents[2] / 'ds-bot/src/client'
    # Never compact a run across a visible separator. Keep numeric caller
    # thresholds for native consumers outside the transcript.
    change(client / 'transcript-compaction.js',
           ("Number.isFinite(b) && (b - a) >= g",
            "Number.isFinite(b) && (typeof g === 'function' ? g(b,a) : (b - a) >= g)"))
    change(client / 'cells.js',
           ("import { createPortal }", """import {needsTimeSeparator} from './upstream/transcript-scroll.mjs'
import { createPortal }"""),
           ('const SEPARATOR_GAP_MS = 30 * 60 * 1000', ''),
           ('separatorGapMs: SEPARATOR_GAP_MS', 'separatorGapMs: needsTimeSeparator'),
           ('(before === undefined || row.time - before >= SEPARATOR_GAP_MS)', 'needsTimeSeparator(row.time,before)'),
           ('start - time >= SEPARATOR_GAP_MS', 'needsTimeSeparator(start,time)'))
    change(ui / 'session-chat.js',
           ('separatorGapMs: SEPARATOR_GAP_MS,', 'separatorGapMs: classic ? SEPARATOR_GAP_MS : readScroll.needsTimeSeparator,'),
           ('(prevTime === undefined || row.time - prevTime >= SEPARATOR_GAP_MS)', 'readScroll.needsTimeSeparator(row.time,prevTime)'),
           (base, upstream + "import {beforePrepend} from './transcript.mjs'\n" + base),
           ('if (scroller && keep) keep.current = scroller.scrollHeight - scroller.scrollTop',
            'if (scroller && keep) keep.current = beforePrepend(scroller,keep,readScroll)'))
    change(ui / 'chat-transcript.js',
           (base, upstream + "import {beforeSend,replyLimit,beforePrepend,afterPrepend} from './transcript.mjs'\n" + base),
           ('if (scroller) keep.current = scroller.scrollHeight - scroller.scrollTop',
            'if (scroller) keep.current = beforePrepend(scroller,keep,readScroll)'),
           ('if (!node || messageJump || stopJumpCentering.current) return false\n    if (keep.current !== null) {\n      node.scrollTop = node.scrollHeight - keep.current',
            'if (!node || messageJump || stopJumpCentering.current) return false\n    if (keep.current !== null) {\n      node.scrollTop = afterPrepend(node,keep)'),
           ('node.scrollTop = node.scrollHeight - keep.current',
            'node.scrollTop = afterPrepend(node,keep)'),
           ('  const earlierTopRef = useRef(null)', """  const beforeReply = useRef(null)
  const earlierTopRef = useRef(null)"""),
           ('      followBottom() {', """      followBottom() {
        beforeReply.current = beforeSend(scrollerRef.current)"""),
           ('      resetFollow() {', """      resetFollow() {
        beforeReply.current = null"""),
           ('  const scrollToBottom = () => {', """  const scrollToBottom = () => {
    beforeReply.current = null"""),
           ('    smoothScrollRef.current = null\n    userBrokeFollowRef.current = true',
            '    beforeReply.current = null\n    smoothScrollRef.current = null\n    userBrokeFollowRef.current = true'),
           ('    const prev = tailActivityRef.current', """    const prev = tailActivityRef.current
    if (messageJump || (prev && (prev.viewedSessionId !== viewedSessionId || prev.activeSessionId !== activeSessionId))) {
      beforeReply.current = null
    }"""),
           ('  const running = sessionRunning || dmWriting', """  const running = sessionRunning || dmWriting
  useEffect(() => {
    // A completed short reply should not affect later, unsolicited deliveries.
    if (!running) beforeReply.current = null
  }, [running])"""),
           ('  const pinTail = useCallback((node, end = scrollEnd(node)) => {', """  const pinTail = useCallback((node, end = scrollEnd(node)) => {
    const limit = follow.current && end > 0 ? replyLimit(node,beforeReply,readScroll) : null
    if (limit !== null) {
      beforeReply.current = null
      smoothScrollRef.current = null
      lastScrollEndRef.current = end
      userBrokeFollowRef.current = true
      notifyBreakFollow()
      follow.current = false
      setFollowing(false)
      node.scrollTop = limit
      noteScrollTop(node)
      lastScrollTopRef.current = node.scrollTop
      return
    }"""))
