import {createElement as h} from 'react'
import {language,t} from './i18n.js'
import {SelectMenu} from './ui/controls.js'

export const l=(en,cn)=>language().startsWith('zh')?cn:en
export const selection=(target,origin)=>target==='https'
  ?{host:'127.0.0.1',origin:origin.trim()}
  :{host:target,origin:''}

export function ForgetDevices({Row,disabled,onCancel,onConfirm}){
  return h(Row,{label:l('Disconnect all devices?','断开所有设备？'),
    hint:l('Turning off access removes all paired phones and browsers. Pair again to reconnect.',
      '关闭后会移除已配对的手机和浏览器。再次连接需要重新扫码。')},
    h('button',{type:'button',className:'bt-soft bt-soft-sm',disabled,onClick:onCancel},t('Cancel')),
    h('button',{type:'button',className:'bt-soft bt-soft-sm',disabled,onClick:onConfirm},
      l('Turn off and remove all','关闭并全部移除')))
}

export function DirectOptions({Row,phone,target,setTarget,origin,setOrigin,disabled}){
  const options=(phone.direct?.addresses??['127.0.0.1']).map(value=>({value,
    label:value==='127.0.0.1'?l('This computer only','仅此电脑'):l('Same network · ','同一网络 · ')+value}))
  options.push({value:'https',label:l('HTTPS address','HTTPS 地址')})
  const hint=target==='https'
    ?l('Forward /v1/link via your HTTPS proxy to 127.0.0.1:8789. Enable WebSocket upgrades.',
      '使用自己的 HTTPS 代理将 /v1/link 转发至 127.0.0.1:8789，启用 WebSocket 升级。')
    :target==='127.0.0.1'
      ?l('For local testing. To pair a phone, choose your trusted network or HTTPS.',
        '仅用于本机测试。连接手机请选择可信网络或 HTTPS 地址。')
      :l('Use trusted Wi-Fi only. This opens port 8789 on the selected address until you quit.',
        '仅在可信网络使用。开启后在所选地址监听 8789 端口，退出时关闭。')
  return h('div',{className:'bt-direct-options'},
    h(Row,{label:l('Connect via','连接地址'),hint,stack:true},
      h(SelectMenu,{'aria-label':l('Connect via','连接地址'),value:target,disabled,options,onChange:setTarget})),
    target==='https'&&h('div',{className:'bt-set-row bt-phone-server'},
      h('input',{className:'bt-input bt-la-code-input',value:origin,
        placeholder:'https://desk.example.com',spellCheck:false,disabled,
        'aria-label':l('HTTPS address','HTTPS 地址'),onChange:e=>setOrigin(e.target.value)})))
}
