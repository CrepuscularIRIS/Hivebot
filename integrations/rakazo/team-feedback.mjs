// Hosted Rakazo feedback is separate from DS-Bot diagnostics and local issues.
import {randomUUID} from 'node:crypto'
const paths=new Set(['/rpc/me','/rpc/feedback/submit'])

export async function feedback(state,req,previous,rpcFor,check,text,navigation){
  const open=req.mode==='open'
  check(['open','review','edit','apply'].includes(req.mode),'feedbackChanged')
  if(!open)check(previous && previous.ticket===req.ticket,'feedbackChanged')
  const {choices,active}=await navigation(state)
  const space=open?(req.spaceId??active):previous.space
  const label=choices.find(s=>s.value===space)?.label
  check(label && (open || previous.label===label),'feedbackChanged')
  const rpc=rpcFor(state,{space},paths)
  const me=await rpc.me()
  check(me?.userId===state.user && me.spaceId===space,'feedbackChanged')
  const enabled=me.billingEnabled===true
  check(open || enabled && previous.enabled,'feedbackChanged')
  let review,draft,sent=false
  if(req.mode==='review'){
    check(!previous.review && ['bug','feedback'].includes(req.kind) && typeof req.description==='string' &&
      req.description.length<=2000 && req.description.trim() && !/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/.test(req.description),'feedbackInput')
    review={kind:req.kind,description:req.description.trim()}
  }else if(req.mode==='edit'){
    check(previous.review,'feedbackChanged')
    draft=previous.review
  }else if(req.mode==='apply'){
    check(previous.review && previous.until>Date.now() && !state.abort.signal.aborted,'feedbackChanged')
    // Ignore any replacement fields from the renderer. The ticket has already been consumed.
    const result=await rpc.feedback.submit(previous.review)
    check(text(result?.id),'feedbackUnknown')
    sent=true
  }
  const ticket=randomUUID()
  state.feedback={ticket,space,label,enabled,review,until:Date.now()+180000}
  return {ticket,feedback:{space,choices,enabled,review,draft,sent}}
}
