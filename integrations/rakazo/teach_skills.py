"""Teach tasks through the existing leased Hive Desk, never through global hooks."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    host, client = src / 'host', src / 'client'
    shutil.copy(HERE / 'teach-skills.mjs', host)
    shutil.copy(HERE / 'teach-ui.js', client)
    with (src.parents[1] / 'app/ui/src/app.css').open('a') as out:
        out.write('\n' + (HERE / 'teach.css').read_text())
    change(host / 'store.js', ('hiveTemplateTasks: {},', 'hiveLessons: {}, hiveTemplateTasks: {},'))
    change(host / 'roster.js',
           ('        delete state.hiveOpenWork?.[id]\n        for(const [key,row]',
            '        delete state.hiveOpenWork?.[id]\n        delete state.hiveLessons?.[id]\n        for(const [key,row]'))
    change(host / 'channel.js',
           ("'agent-import', 'bot-templates',", "'hive-teach', 'agent-import', 'bot-templates',"),
           ("import { agentImport }", """import { teach,withTaughtSkill } from './teach-skills.mjs'
import { agentImport }"""),
           ("        case 'agent-import':", """        case 'hive-teach':
          if(!allowPins||remote||meta?.validatePageAsk)return fail('Desktop only','bot/refused')
          await rt.load()
          return ok(await teach(rt,body))
        case 'agent-import':"""),
           ("""            checkPair(images,body.sessionId,remote)
            delivered = await rt.sendUser({""", """            checkPair(images,body.sessionId,remote)
            const taughtText=allowPins&&!remote&&!meta?.validatePageAsk&&body.helperParent===undefined
              ?withTaughtSkill(rt,resolveSendTarget(body.sessionId),text):text
            delivered = await rt.sendUser({"""),
           ("""                ...(text === '' ? [] : [{ type: 'text', text }]),
                ...imageBlocks,""", """                ...(taughtText === '' ? [] : [{ type: 'text', text:taughtText }]),
                ...imageBlocks,"""))
    change(client / 'local.js',
           ("import { deskKey }", """import { useTeaching } from './teach-ui.js'
import { deskKey }"""),
           ('  const [restore,setRestore]=useState(false)', """  const [restore,setRestore]=useState(false)
  const lesson=useTeaching({roster,sid,actions,manual,readOnly,point,call,canvas,close,release:()=>{
    setHeld(false);setRestore(false);void call({op:'release'})
  }})"""),
           ('    const answer=await call(req)', '    const answer=await lesson.deliver(req)'),
           ("      btn(point?l('Cancel'", """      lesson.button,
      !lesson.panel&&!lesson.recording&&btn(point?l('Cancel'"""),
           ("      btn(l('Screenshot','截屏'),save,", """      !lesson.panel&&!lesson.recording&&btn(l('Screenshot','截屏'),save,"""),
           ("btn(takeLabel,toggle,{ref:takeButton,className:'hv-primary',disabled:busy||",
            "btn(takeLabel,toggle,{ref:takeButton,className:'hv-primary',disabled:busy||lesson.busy||"),
           ("      btn(h(CloseIcon),close,{'aria-label':l('Close','关闭'),className:'hv-x'})),",
            """      btn(h(CloseIcon),close,{'aria-label':l('Close','关闭'),className:'hv-x'})),
    lesson.bar,lesson.panel,"""),
           ("    src?h('img',{className:'hv-screen'", "    lesson.panel?null:src?h('img',{className:'hv-screen'"),
           ("    h('div',{className:'hv-bottom',role:'status'},manual", "    !lesson.panel&&h('div',{className:'hv-bottom',role:'status'},manual"))
