// A single native retry for a running engine. Never replay the last turn.
export function hostRecovery(now = () => performance.now()) {
  let retryAfter = -Infinity
  return (error, state) => {
    if (error?.hiveHostExit !== true || !state.revealed || !state.mainReady ||
        !state.hostReady || state.busy || state.quitting) return false
    const time = now()
    if (time < retryAfter) return false
    retryAfter = time + 60_000
    return true
  }
}
