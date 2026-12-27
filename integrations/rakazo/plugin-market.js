import {createElement as h,useEffect,useState} from 'react'
import {ChevronLeftIcon,SearchIcon,CheckIcon} from './icons.js'
import {PluginMark} from './plugin-marks.js'
import {language,t} from './i18n.js'
import {call} from './api.js'
import {matchesPluginQuery} from './upstream/plugin-search.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
export const marketLabel=()=>l('Plugin marketplace','插件市场')
const hint=text=>h('div',{className:'bt-set-hint'},text)
const label=part=>part==='skills'?l('Skills','技能'):l('MCP connector','MCP 连接器')
const glyph=item=>h('span',{className:'bt-plg-icon'},h(PluginMark,{plugin:{...item,id:item.id||item.source,custom:true}}))
const onlineSource=source=>/^https:/i.test(source)

export function PluginMarket({back}){
  const [catalog,setCatalog]=useState({entries:[],installed:[],unavailable:[]})
  const [query,search]=useState('')
  const [tab,select]=useState('all')
  const [detail,show]=useState(null)
  const [parts,choose]=useState([])
  const [source,enter]=useState('')
  const [confirm,ask]=useState(null)
  const [busy,wait]=useState(false)
  const [notice,report]=useState('')
  const [error,fail]=useState('')
  const [fresh,highlight]=useState('')
  const [limit,more]=useState(16)
  const errors={
    source:l('Use a public GitHub URL without credentials.','请填入不含凭据的 GitHub 公开仓库地址。'),
    stale:l('The library or preview changed. Open a new preview.','共享能力或预览已变化，请重新预览。'),
    large:l('This plugin exceeds the desktop size limit.','插件超出桌面大小限制。'),
    network:l('Could not reach GitHub. Check the network and retry.','无法访问 GitHub，请检查网络并重试。'),
    version:l('Another version is installed. Remove it before changing versions.','已安装其他版本。切换版本前请先移除旧版。'),
    conflict:l('A capability already uses that name. Nothing was replaced.','与现有能力重名，未覆盖任何内容。'),
    format:l('Cannot read or save this plugin. Check the source and permissions.','无法读取或保存插件，请检查来源和权限。')
  }
  const button=(text,onClick,disabled=false,cls='bt-plg-btn',props={})=>
    h('button',{type:'button',className:cls,disabled:disabled||busy,onClick,...props},text)
  function reset(){ask(null);fail('');report('');highlight('')}
  async function run(body){
    reset();wait(true)
    try{
      const data=await call('hive-market',body)
      if(!data.ok){fail(errors[data.reason]||errors.format);return}
      const {preview,installed}=data
      setCatalog(old=>({...old,...data}))
      if(body.op==='preview'){
        const current=installed.find(i=>i.source===preview.source)
        choose(current?.parts??[...new Set(preview.components.map(c=>c.part))])
        show({...preview,token:data.token})
      }else if(body.op==='apply'||body.op==='remove'){
        show(null);select('installed');search('');more(16)
        if(body.op==='apply')highlight(body.source)
        report(body.op==='apply'?l('Saved to Shared capabilities. Assign access in Tools.','已存入共享能力。请在「工具」中分配权限。'):
          l('Removed from Shared capabilities.','已从共享能力移除。'))
      }
    }catch{fail(errors.format)}finally{wait(false)}
  }
  useEffect(()=>{void run({op:'catalog'})},[])
  const preview=s=>run({op:'preview',source:s,online:onlineSource(s)})
  const current=detail&&catalog.installed.find(i=>i.source===detail.source)
  const toolbar=h('div',{className:'bt-plg-sub-head'},
    button(h(ChevronLeftIcon),()=>{reset();if(detail)show(null);else back()},false,'bt-plg-refresh',{'aria-label':t('Back')}),
    h('h3',null,marketLabel()),busy&&h('span',{role:'status'},l('Loading…','加载中…')))
  const message=error?h('div',{role:'alert',className:'bt-error'},error):
    notice?h('div',{role:'status',className:'bt-plg-banner'},notice):null
  function remove(row){
    return button(confirm===row.source?l('Confirm removal','确认移除'):l('Remove','移除'),
      ()=>confirm===row.source?run({op:'remove',source:row.source,revision:catalog.revision}):ask(row.source))
  }
  if(detail){
    const same=current&&parts.length===current.parts.length&&parts.every(p=>current.parts.includes(p))
    return h('div',{className:'bt-plugins-page hv-market'},toolbar,message,
      h('div',{className:'bt-plg-detail-top'},glyph(detail),h('div',{className:'bt-plg-text'},
        h('strong',null,detail.name),hint([detail.version,detail.author,detail.license].filter(Boolean).join(' · ')))),
      detail.description&&h('div',null,detail.description),
      h('div',{className:'hv-market-source'},hint(detail.source),hint(detail.sha),hint(detail.digest)),
      h('section',{className:'bt-set-card'},['skills','connector'].map(part=>{
        const components=detail.components.filter(c=>c.part===part)
        return !components.length?null:h('label',{className:'bt-set-row',key:part},
          h('input',{type:'checkbox',disabled:busy,'aria-label':label(part),checked:parts.includes(part),
            onChange:()=>choose(parts.includes(part)?parts.filter(p=>p!==part):[...parts,part])}),
          h('div',{className:'bt-set-copy'},h('strong',null,label(part)+' · '+components.length),
            components.map(c=>h('div',{key:c.name,className:'hv-market-item'},c.name,hint(c.description)))))
      })),
      detail.skipped.length>0&&hint(l('Skipped','已跳过')+' · '+detail.skipped.join(', ')),
      hint(l('Only install trusted sources. New components start unassigned. Removing a part clears its Bot and pack assignments.',
        '只安装可信来源。新增组件默认不分配。移除组件会同时清除对应的 Bot 和能力包关联。')),
      detail.source==='example:mcp-server'&&hint(l('Example endpoint only. No live documentation server.','示例地址不提供实际文档服务。')),
      h('div',{className:'hv-market-actions'},current&&remove(current),
        button(current?l('Save changes','保存更改'):l('Install','安装'),
          ()=>run({op:'apply',revision:catalog.revision,source:detail.source,token:detail.token,digest:detail.digest,parts}),
          !parts.length||same,'bt-send bt-soft-sm')))
  }
  const installed=tab==='installed'
  const rows=installed?catalog.installed.filter(i=>[i.name,i.source,...i.names].join(' ').toLowerCase().includes(query.toLowerCase())):
    catalog.entries.filter(entry=>matchesPluginQuery(entry,query)&&(tab==='all'||(tab==='skills'?!entry.hasConnector:entry.hasConnector)))
  return h('div',{className:'bt-plugins-page hv-market'},toolbar,
    h('div',{className:'bt-plg-bar'},
      h('label',{className:'bt-plg-search'},h(SearchIcon),h('input',{type:'search','aria-label':t('Search plugins'),
        placeholder:t('Search plugins'),value:query,onChange:e=>{search(e.target.value);more(16);ask(null)}})),
      button(l('Load public catalogs','加载公开目录'),()=>{select('all');run({op:'catalog',online:true})},false,'bt-plg-pill')),
    h('div',{className:'bt-plg-cats'},[['all',l('All','全部')],['skills',label('skills')],['connector','MCP'],
      ['installed',l('Installed','已安装')+' · '+catalog.installed.length]].map(([id,text])=>button(text,
        ()=>{reset();select(id);more(16)},false,'',{key:id,'aria-pressed':tab===id}))),
    message,
    catalog.unavailable.length>0&&hint(l('Unavailable. Retry loading the public catalogs.','暂不可用，可重新加载公开目录。')+' '+catalog.unavailable.join(', ')),
    catalog.incomplete&&catalog.unavailable.length<2&&hint(l('Some details could not be loaded. Reload to retry.','部分插件信息未加载，请重新加载目录重试。')),
    catalog.skipped>0&&hint(l('Filtered or incomplete entries','已筛除或信息不全的条目')+' · '+catalog.skipped),
    h('div',{className:'bt-plg-grid'},rows.slice(0,limit).map(item=>{
      const s=item.fetchSource??item.source
      const added=installed||catalog.installed.some(i=>i.source===(item.installedSource??s))
      return h('div',{className:'bt-plg-tile',key:item.id??s,'data-active':added?'':undefined,'data-fresh':item.source===fresh?'':undefined},
        h('button',{className:'bt-plg-main',type:'button',disabled:busy,onClick:()=>preview(s)},
          glyph(item),h('span',{className:'bt-plg-text'},
            h('span',{className:'bt-plg-name'},h('span',{className:'bt-plg-label'},item.displayName??item.name),added&&h(CheckIcon)),
            h('span',{className:'bt-plg-sub'},installed?item.names.join(', '):[item.registry,item.hasConnector?'MCP':'',item.skillCount?label('skills')+' · '+item.skillCount:''].filter(Boolean).join(' · ')))),
        installed?remove(item):button(l('Preview','预览'),()=>preview(s)))
    })),
    !busy&&!rows.length&&hint(l('No matching plugins','没有匹配的插件')),
    rows.length>limit&&button(l('Show more','显示更多'),()=>more(limit+24)),
    confirm&&hint(l('Removing a plugin also clears its Bot and pack assignments.','移除插件会同时清除相关的 Bot 和能力包关联。')),
    h('section',{className:'bt-plg-section'},
      h('div',{className:'bt-plg-sec-head'},h('h3',null,l('From GitHub','从 GitHub 添加'))),
      h('form',{className:'bt-plg-bar',onSubmit:e=>{e.preventDefault();if(!busy&&source.trim())preview(source.trim())}},
        h('input',{className:'bt-input',value:source,'aria-label':l('Repository URL','仓库地址'),placeholder:'https://github.com/owner/repo#folder',
          maxLength:2048,onChange:e=>enter(e.target.value)}),
        h('button',{type:'submit',className:'bt-plg-btn',disabled:busy||!source.trim()},l('Preview','预览'))),
      hint(l('Public catalogs can make hundreds of anonymous GitHub requests. Remote previews also use GitHub. No credentials needed.',
        '加载 Cursor、xAI 目录可能向公开 GitHub 发出数百次匿名请求。远端预览也会访问 GitHub，无需密钥。'))))
}
