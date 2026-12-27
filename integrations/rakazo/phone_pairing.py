"""Add a direct DS-Bot phone transport without publishing the team HTTP port."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    client, host = src / 'client', src / 'host'
    shutil.copy(HERE / 'phone-direct.mjs', host)
    shutil.copy(HERE / 'phone-access.js', client)
    for file in ('remote.js', 'phone.js'):
        change(host / file, ('    delete phone.pairing', """    delete phone.pairing
    delete phone.direct
    if(phone.mode==='direct')delete phone.server"""))
    change(host / 'phone.js',
           ("import { hostname }", """import { localAddresses, directSettings, directServer, sameDevices, loopback } from './phone-direct.mjs'
import { hostname }"""),
           ("'custom-relay', 'tailscale', 'ssh']", "'custom-relay', 'tailscale', 'ssh', 'direct']"),
           ("  const read = () => {", """  let forgetting=false
  let addresses
  const read = () => {"""),
           ('    registry = new DeviceRegistry(data.devices, (devices) => { data.devices = devices; write() })',
            """    if(data.mode==='direct')data.on=false
    registry = new DeviceRegistry(data.devices, (devices) => { data.devices = devices; if(!forgetting)write() })"""),
           ('    registry = new DeviceRegistry([], (devices) => { data.devices = devices; write() })',
            """    registry = new DeviceRegistry([], (devices) => { data.devices = devices; if(!forgetting)write() })"""),
           ('JSON.stringify(data, null, 2)', "JSON.stringify(data.mode==='direct'?{...data,on:false}:data, null, 2)"),
           ("    if (mode === 'official') return DEFAULT_SERVER", """    if(mode==='direct')return directServer(data.direct,link?.listeningPort,LINK_PATH)
    if (mode === 'official') return DEFAULT_SERVER"""),
           ("    if (mode === 'official') return `official:", """    if(mode==='direct')return 'direct:'+JSON.stringify(data.direct)
    if (mode === 'official') return `official:"""),
           ("    admits: (deviceId, key) => registry.admits", "    admits: (deviceId, key) => myGen===runGen && registry.admits"),
           ("    authorize: (deviceId, key, hello) => registry.authorize", "    authorize: (deviceId, key, hello) => myGen===runGen && registry.authorize"),
           ("      reconcileFeed(joined)", """      reconcileFeed(joined)
      rt.notifyLive?.()"""),
           ("  const startSshLink = (myGen) => {\n    const ssh = sshConfig()", """  const startSshLink = (myGen, local) => {
    // Native direct listener, no tunnel, no relay and no change to the team origin.
    const ssh = local ? {managed:false,localPort:local.host===loopback&&!local.origin?0:DEFAULT_DIRECT_PORT} : sshConfig()"""),
           ("          host: '127.0.0.1',\n          port: ssh.localPort,", """          host: local?.host ?? '127.0.0.1',
          port: ssh.localPort,"""),
           ("      startSshLink(myGen)", """      startSshLink(myGen)
    } else if(mode==='direct'){
      const direct=directSettings(data.direct)
      if(!direct){transportStatus='offline';transportError='Select an available local address';return}
      startSshLink(myGen,direct)"""),
           ("      customServer: data.server || '',", """      customServer: data.server || '',
      ...(mode==='direct'?{direct:{addresses:addresses??=localAddresses(),selected:data.direct}}:{}),"""),
           ("        const beforeMode = effectiveMode()", """        const beforeMode = effectiveMode()
        if(body.forgetDevices!==undefined){
          if(body.on!==false||!sameDevices(rt.phoneView().phones,body.forgetDevices))
            throw invalid('Paired devices changed. Check the list and try again.')
          data.on=false
          pairing=null
          registry.closePairing()
          const ended=stop()
          // Remove the entire confirmed snapshot in one durable write. The native
          // single-device retry path still owns any unpersisted revocations.
          forgetting=true
          try{
            for(const device of registry.list()){
              unpersistedRevocations.set(device.deviceId,device)
              registry.revoke(device.deviceId)
              pushRegistrations.delete(device.deviceId)
            }
            revokingWrite=true
            write()
          }finally{
            forgetting=false
            revokingWrite=false
            rt.notifyLive?.()
            await ended
          }
          break
        }
        if(body.mode==='direct'||beforeMode==='direct'){
          if(data.on && ((body.mode && body.mode!==beforeMode)||body.direct!==undefined||body.server!==undefined))
            throw invalid('Turn off phone access first')
          if(body.mode==='direct'||(!body.mode&&body.server===undefined)){
            if(body.server!==undefined||body.ssh!==undefined||body.tailscale!==undefined)
              throw invalid('Choose one connection mode')
            if(body.mode==='direct'||body.on===true||body.direct!==undefined){
              addresses=localAddresses()
              const selected=directSettings(body.direct??{host:loopback},addresses)
              if(!selected)throw invalid('Select a local address or enter an HTTPS origin')
              data.direct=selected
            }
          }
        }"""),
           ("        identity()\n        write()\n        break", """        try{
          identity()
          write()
        }catch(error){
          if(effectiveMode()==='direct'){data.on=false;registry.closePairing();pairing=null;await stop()}
          throw error
        }
        break"""),
           ("        if (beforeUrl !== serverUrl() || beforeMode !== effectiveMode())", "        if (!data.on || beforeUrl !== serverUrl() || beforeMode !== effectiveMode())"))
    change(client / 'phone-page.js',
           ("import { browserPairingUrl }", """import { DirectOptions, ForgetDevices, l, selection } from './phone-access.js'
import { browserPairingUrl }"""),
           ("  ['ssh', 'SSH tunnel'],", """  ['ssh', 'SSH tunnel'],
  ['direct', 'Direct'],"""),
           ("if (phone.mode === 'official'", "if (phone.mode === 'direct' || phone.mode === 'official'"),
           ("  const ts = { ...DEFAULT_TS", """  const [forget,setForget]=useState(null)
  const [target,setTarget]=useState('127.0.0.1')
  const [origin,setOrigin]=useState('')
  const direct=mode==='direct'
  const enable=async()=>{
    if(direct&&target==='https'&&!origin.trim())
      return Promise.reject(new Error(l('Enter an HTTPS address.','请输入 HTTPS 地址。')))
    try{
      return await actions.phoneSet(direct?{on:true,mode:'direct',direct:selection(target,origin)}:{on:true})
    }catch(err){
      if(direct&&err?.message?.includes('Select a local address or enter an HTTPS origin'))
        throw new Error(target==='https'
          ?l('Enter an HTTPS address without a path, username or query.','请填写 HTTPS 地址，不要包含路径、用户名或查询参数。')
          :l('Choose an available local address.','请选择可用的本机地址。'))
      throw err
    }
  }
  useEffect(()=>{
    setForget(null)
    const selected=phone.direct?.selected
    setTarget(selected?.origin?'https':selected?.host??'127.0.0.1')
    setOrigin(selected?.origin??'')
  },[mode,phone.on])
  const ts = { ...DEFAULT_TS"""),
           ("  const [, tick] = useState(0)", """  const [, tick] = useState(0)
  const expired=phone.pairing && Date.now()>=phone.pairing.expiresAt
  const switchOff=ids=>{
    wantPairRef.current=false
    setWantPair(false)
    setForget(null)
    void run(actions.phoneSet({on:false,forgetDevices:ids}))
  }"""),
           ("tick(count => count + 1), 15_000", "tick(count => count + 1), 1_000"),
           ("void run(actions.phoneSet({ on: true }))", "void run(enable())"),
           ("            if (!on) { wantPairRef.current = false; setWantPair(false) }\n            void run(actions.phoneSet({ on }))", """            if(on){void run(enable());return}
            const ids=phone.phones.map(entry=>entry.id)
            if(ids.length)setForget(ids)
            else switchOff(ids)"""),
           ("      h(Row, { label: t('Connection mode')", """      forget&&h(ForgetDevices,{Row,disabled:readOnly||busy,onCancel:()=>setForget(null),onConfirm:()=>switchOff(forget)}),
      h(Row, { label: t('Connection mode')"""),
           ("""            disabled: busy || readOnly,
            onClick: () => switchMode(id),
          }, t(label))))),""", """            disabled: busy || readOnly || (phone.on&&(direct||id==='direct')),
            onClick: () => switchMode(id),
          }, id==='direct'?l('Direct','直连'):t(label))))),
      phone.on&&!direct&&h('div',{className:'bt-set-row'},h('span',{className:'bt-set-hint'},
        l('Turn off phone access before switching to Direct.','切换到直连前，请先关闭手机访问。'))),
      direct&&h(DirectOptions,{Row,phone,target,origin,disabled:readOnly||busy||phone.on,
        setTarget:value=>{setTarget(value);setError(null)},setOrigin:value=>{setOrigin(value);setError(null)}}),"""),
           ("settingId: 'phone-pair' }, phone.pairing", "settingId: 'phone-pair' }, phone.pairing&&!expired"),
           ("          phone.server ? h('span'", """          h('div',{className:'bt-phone-pair-actions'},
            h('button',{type:'button',className:'bt-soft bt-soft-sm',disabled:busy||readOnly,
              onClick:()=>copyText('mobile',phone.pairing.uri)},copiedKey==='mobile'?t('Copied'):l('Copy phone link','复制手机配对链接'))),
          h('span',{className:'bt-set-hint'},l('Keep this link private. Anyone with it can pair.','请勿分享此链接，持有者可以配对。')),
          phone.server ? h('span'"""),
           ("        hint: mode === 'ssh' && ssh.managed && ssh.remoteBind === '127.0.0.1' && !phone.server", """        hint: expired?l('Code expired. Create a new one.','配对码已过期，请重新生成。'):mode === 'ssh' && ssh.managed && ssh.remoteBind === '127.0.0.1' && !phone.server"""),
           ("""          h('span', null, t('Scan this code with the DS Bot app on your phone.')),""",
            """          h('span', null, direct&&target==='127.0.0.1'?l('Local test code. A separate phone cannot reach this computer.','本机测试码，其他设备无法连接。'):t('Scan this code with the DS Bot app on your phone.')),"""),
           ("        hint: entry.connected ?", """        hint: entry.revoking?l('Disconnected. Retry removal to save.','已断开，请重试移除以保存。'):entry.connected ?"""))
