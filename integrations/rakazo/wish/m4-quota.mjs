// A subscription limit is not a transient RPM error. Keep the original
// provider and never replay a started request on another model or key.
let until = 0
export const expertQuota = () => Date.now() < until

function isPlanLimit(failure) {
  const detail = failure?.message ?? ''
  return /\b2056\b/.test(detail) && /Token Plan|用量上限/i.test(detail)
}
const exhausted = () => ({type:'finish',reason:{kind:'error',failure:{
  code:'QUOTA',message:'MiniMax M4 · Token Plan 用量已达上限（2056）。请在订阅额度恢复后重试，或将方案交给 Plan。'
}}})

export async function* withQuota(stream) {
  if(expertQuota()) { yield exhausted(); return }
  try {
    for await (const part of stream) {
      if(part.type==='finish' && part.reason?.kind==='error' && isPlanLimit(part.reason.failure)){
        until=Date.now()+60000
        yield exhausted()
        return
      }
      yield part
    }
  } catch(error) {
    if(!isPlanLimit(error))throw error
    until=Date.now()+60000
    yield exhausted()
  }
}
