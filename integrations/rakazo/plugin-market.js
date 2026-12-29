import {createElement as h,useEffect,useState,useRef} from 'react'
import {ChevronLeftIcon,SearchIcon,CheckIcon} from './icons.js'
import {SelectMenu} from './ui/controls.js'
import {PluginMark} from './plugin-marks.js'
import {language,t} from './i18n.js'
import {call} from './api.js'
import {matchesPluginQuery,skillPacks,browseSkillPacks,skillDirectoryQuery,
  filterSkillDirectoryResults,SKILL_DIRECTORY_DEBOUNCE_MS} from './upstream/plugin-search.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
export const marketLabel=()=>l('Plugin marketplace','插件市场')
const hint=text=>h('div',{className:'bt-set-hint'},text)
const label=part=>part==='skills'?l('Skills','技能'):l('MCP connector','MCP 连接器')
const glyph=item=>h('span',{className:'bt-plg-icon'},h(PluginMark,{plugin:{...item,id:item.id||item.source,custom:true}}))
const onlineSource=source=>/^https:/i.test(source)

// Only the Skills tab can opt in. Keep queries in this panel's memory and
// ignore superseded requests even if the old response arrives last.
function useDirectory(query,enabled){
  const cache=useRef(new Map())
  const [state,save]=useState(null)
  const [attempt,retry]=useState(0)
  const {term,eligible}=skillDirectoryQuery(query,state?.term??'')
  useEffect(()=>{
    if(!enabled||!eligible){
      if(!enabled)cache.current.clear()
      save(null)
      return
    }
    let current=true
    save(null)
    const timer=setTimeout(async()=>{
      const cached=cache.current.get(term)
      if(cached?.until>Date.now()){save(cached);return}
      try{
        const data=await call('hive-market',{op:'directory',query:term,online:true})
        if(!current)return
        if(!data.ok)throw Error()
        const result={term,results:data.results,until:Date.now()+60000}
        if(cache.current.size>=32)cache.current.delete(cache.current.keys().next().value)
        cache.current.set(term,result)
        save(result)
      }catch{if(current)save({term,error:true})}
    },SKILL_DIRECTORY_DEBOUNCE_MS)
    return ()=>{current=false;clearTimeout(timer)}
  },[term,eligible,enabled,attempt])
  if(!enabled||!eligible)return {}
  return state?.term===term?{...state,retry:()=>retry(n=>n+1)}:{pending:true}
}

function ComponentRow({component:c,compact}){
  const count=c.files.length
  const info=h('div',null,hint(c.description),count>0&&h('ul',{className:'hv-files'},
    c.files.map(path=>h('li',{key:path},path))))
  if(!compact&&count<=3)return h('div',{className:'hv-market-item'},c.name,info)
  return h('details',{className:'hv-market-item'},
    h('summary',null,c.name,count>0&&h('span',{className:'bt-tag'},l('Files','文件')+' · '+count)),info)
}

export function PluginMarket({back,bots=[],onAccess}){
  const [member,chooseMember]=useState('')
  const [catalog,setCatalog]=useState({entries:[],installed:[],unavailable:[]})
  const [query,search]=useState('')
  const [tab,select]=useState('all')
  const [detail,show]=useState(null)
  const [optedIn,optIn]=useState(false)
  const skills=tab==='skills'
  const directory=useDirectory(query,skills&&optedIn)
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
        const offered=new Set(preview.components.map(c=>c.part))
        const selected=new Set(current?.parts??[])
        if(skills&&offered.has('skills'))selected.add('skills')
        choose(skills||current?[...selected]:[...offered])
        show({...preview,token:data.token})
      }else if(body.op==='apply'||body.op==='remove'){
        optIn(false);show(null);select('installed');search('');more(16)
        if(body.op==='apply')highlight(body.source)
        report(body.op==='apply'&&onAccess?l('Saved to Shared capabilities. Review access below.','已存入共享能力。可在下方管理成员权限。'):
          body.op==='apply'?l('Saved to Shared capabilities. Assign access in Tools.','已存入共享能力。请在「工具」中分配权限。'):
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
        if(skills&&part==='connector'&&components.length)
          return hint(l('Connectors are unchanged in Skills. Manage them under All.','技能页不更改连接器，请在「全部」中管理。'))
        return !components.length?null:h('div',{className:'bt-set-row hv-components',key:part},
          h('div',{className:'bt-set-copy'},
            h('label',null,
              h('input',{type:'checkbox',disabled:busy,'aria-label':label(part),checked:parts.includes(part),
                onChange:()=>choose(parts.includes(part)?parts.filter(p=>p!==part):[...parts,part])}),
              h('strong',null,label(part)+' · '+components.length)),
            components.map(c=>h(ComponentRow,{key:c.name,component:c,compact:components.length>3}))))
      })),
      detail.skipped.length>0&&hint(l('Skipped','已跳过')+' · '+detail.skipped.join(', ')),
      hint(l('Only install trusted sources. New components start unassigned. Removing a part clears its Bot and pack assignments.',
        '只安装可信来源。新增组件默认不分配。移除组件会同时清除对应的 Bot 和能力包关联。')),
      detail.source==='example:mcp-server'&&hint(l('Example endpoint only. No live documentation server.','示例地址不提供实际文档服务。')),
      h('div',{className:'hv-market-actions'},current&&(!skills||!current.parts.includes('connector'))&&remove(current),
        button(current?l('Save changes','保存更改'):l('Install','安装'),
          ()=>run({op:'apply',revision:catalog.revision,source:detail.source,token:detail.token,digest:detail.digest,parts}),
          !parts.length||same,'bt-send bt-soft-sm')))
  }
  const installed=tab==='installed'
  const packs=skills?skillPacks(catalog.entries,query).map(i=>({...i,installedSource:i.installedSource??i.source})):[]
  const localSources=new Set(packs.map(i=>i.installedSource.toLowerCase()))
  const activeSkills=new Set(catalog.installed.filter(i=>i.parts.includes('skills')).map(i=>i.source.toLowerCase()))
  const remote=filterSkillDirectoryResults(directory.results??[],localSources)
  const rows=installed?catalog.installed.filter(i=>[i.name,i.source,...i.names].join(' ').toLowerCase().includes(query.toLowerCase())):
    skills?browseSkillPacks(packs,activeSkills,query):
    catalog.entries.filter(entry=>matchesPluginQuery(entry,query)&&(tab==='all'||entry.hasConnector))
  return h('div',{className:'bt-plugins-page hv-market'},toolbar,
    h('div',{className:'bt-plg-bar'},
      h('label',{className:'bt-plg-search'},h(SearchIcon),h('input',{type:'search','aria-label':t('Search plugins'),
        placeholder:t('Search plugins'),value:query,onChange:e=>{search(e.target.value);more(16);ask(null)}})),
      button(l('Load public catalogs','加载公开目录'),()=>{optIn(false);select('all');run({op:'catalog',online:true})},false,'bt-plg-pill')),
    h('div',{className:'bt-plg-cats'},[['all',l('All','全部')],['skills',label('skills')],['connector','MCP'],
      ['installed',l('Installed','已安装')+' · '+catalog.installed.length]].map(([id,text])=>button(text,
        ()=>{reset();if(id!=='skills')optIn(false);select(id);more(16)},false,'',{key:id,'aria-pressed':tab===id}))),
    skills&&h('label',{className:'bt-set-row hv-directory'},
      h('input',{type:'checkbox',checked:optedIn,onChange:e=>optIn(e.target.checked),'aria-label':'skills.sh'}),
      h('div',{className:'bt-set-copy'},h('strong',null,l('Search skills.sh','搜索 skills.sh')),
        hint(l('While enabled, searches of 2–100 characters go to skills.sh. Leaving Skills turns it off.',
          '开启后会将 2 至 100 字的搜索词发送给 skills.sh，切换分类即关闭。')))),
    message,
    installed&&catalog.installed.length>0&&onAccess&&bots.length>0&&h('div',{className:'bt-set-row hv-market-access'},
      h('div',{className:'bt-set-copy'},h('strong',null,l('Bot access','成员权限')),
        hint(l('Review each component under Capabilities. Selecting a Bot grants nothing.',
          '在「能力」中逐项分配。选择成员不会自动授权。'))),
      h(SelectMenu,{'aria-label':l('Choose a Bot','选择成员'),value:member,onChange:chooseMember,
        placeholder:l('Choose a Bot','选择成员'),options:bots.map(bot=>({value:bot.id,label:bot.name}))}),
      button(l('Review access','管理权限'),()=>onAccess(member),!bots.some(b=>b.id===member))),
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
    directory.pending&&h('div',{role:'status',className:'bt-set-hint'},l('Searching skills.sh…','正在搜索 skills.sh…')),
    directory.error&&h('div',{role:'alert',className:'hv-directory-error'},
      l('Could not search skills.sh.','无法搜索 skills.sh。'),button(l('Retry','重试'),directory.retry)),
    !busy&&!rows.length&&!directory.pending&&!directory.error&&!remote.length&&hint(l('No matching plugins','没有匹配的插件')),
    rows.length>limit&&button(l('Show more','显示更多'),()=>more(limit+24)),
    remote.length>0&&h('section',{className:'bt-plg-section hv-results'},
      h('div',{className:'bt-plg-sec-head'},h('h3',null,'skills.sh')),
      hint(l('Unreviewed results. Check the GitHub repository before adding a pack.','搜索结果未经审核，添加前请核对 GitHub 仓库。')),
      h('div',{className:'bt-plg-grid'},remote.map(item=>{
        const saved=catalog.installed.find(i=>i.source.toLowerCase()===item.source)
        const open=()=>preview(saved?.fetchSource??item.source)
        return h('div',{className:'bt-plg-tile',key:item.source},
          h('button',{className:'bt-plg-main',type:'button',disabled:busy,onClick:open},
            glyph(item),h('span',{className:'bt-plg-text'},
              h('span',{className:'bt-plg-name'},h('span',{className:'bt-plg-label'},item.name),activeSkills.has(item.source)&&h(CheckIcon)),
              h('span',{className:'bt-plg-sub'},item.repository))),
          button(l('Preview','预览'),open))
      }))),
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
