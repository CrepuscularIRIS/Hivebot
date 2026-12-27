import {createElement as h,createContext,useContext,useEffect,useLayoutEffect,useRef,useState} from 'react'
import {call} from './api.js'
import {language,t} from './i18n.js'
import {Dialog} from './ui/dialog.js'
import {ChevronLeftIcon,ChevronRightIcon,ImageIcon,TrashIcon,CodeIcon} from './icons.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
export const ProductContext=createContext(null)
export function productScope(roster,sessionId,messageId){
  const owner=(roster.roomsById?.[sessionId]??roster.byId?.[sessionId])?.id
  return owner?{owner,sessionId,messageId}:null
}
const composers=new Map()
export function useProductDraft(sessionId,textRef,actions,field){
  useLayoutEffect(()=>{
    if(!sessionId||!globalThis.dsBotApp?.localDesk)return
    const target={text:()=>textRef.current,append:value=>{
      const start=textRef.current.length
      if(!field.current||field.current.disabled||field.current.readOnly)return false
      return actions.insertText((start?'\n\n':'')+value,{start,end:start})
    }}
    composers.set(sessionId,target)
    return ()=>{if(composers.get(sessionId)===target)composers.delete(sessionId)}
  },[sessionId,textRef,actions,field])
}
const messages=()=>({
  full:l('Remove an item first. The cart holds 50.','购物车已满 50 件，请先移除商品。'),
  mention:l('Mention one bot in the draft before checkout.','请先在输入框里 @ 一位群成员机器人。'),
  waiting:l('Answer the pending question first.','请先处理待回答的问题。'),
  draft:l('Check your current draft and try again.','请先检查当前草稿，再重试。'),
  stale:l('The chat or product changed. Reopen it.','会话或商品已变化，请重新打开。'),
  invalid:l('Could not display these products.','无法显示这些商品。')
})
const problem=err=>messages()[err?.shop]??l('Could not load products. Try again.','无法加载商品，请重试。')
async function request(scope,op,extra={},signal){
  const result=await call('reply-pages',{...scope,...extra,op:'shop-'+op},signal)
  if(result.shopError)throw Object.assign(Error(),{shop:result.shopError})
  return result
}
const btn=(text,onClick,props={})=>h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick,...props},text)
const icon=(text,Icon,onClick,props={})=>h('button',{type:'button',className:'bt-icon-btn',onClick,title:text,'aria-label':text,...props},h(Icon))
// One revalidation per chat, regardless of the number of visible cards.
const carts=new Map()
const cartKey=scope=>JSON.stringify([scope?.owner,scope?.sessionId])
const refresh=scope=>carts.get(cartKey(scope))?.sync()
const refFor=({index,fingerprint})=>({index,fingerprint})
function useCart(scope){
  const [snapshot,set]=useState(null)
  const key=cartKey(scope)
  useEffect(()=>{
    if(!scope)return
    let cart=carts.get(key)
    if(!cart){
      const publish=entries=>{
        cart.snapshot={key,entries}
        for(const update of cart.listeners)update(cart.snapshot)
      }
      cart={listeners:new Set(),sync:()=>{
        cart.active?.abort()
        const controller=cart.active=new AbortController()
        request(scope,'cart',{},controller.signal).then(data=>{
          if(!controller.signal.aborted)publish(data.entries)
        },()=>{if(!controller.signal.aborted)publish([])})
      }}
      carts.set(key,cart)
      cart.sync()
    }
    cart.listeners.add(set)
    if(cart.snapshot)set(cart.snapshot)
    return ()=>{
      cart.listeners.delete(set)
      if(!cart.listeners.size){cart.active.abort();carts.delete(key)}
    }
  },[key])
  return snapshot?.key===key?snapshot.entries:[]
}
function useShopAction(){
  const [busy,wait]=useState(false),[error,report]=useState('')
  const active=useRef(null)
  useEffect(()=>()=>active.current?.abort(),[])
  async function run(fn){
    if(active.current)return
    const ctrl=active.current=new AbortController()
    wait(true)
    report('')
    try{await fn(ctrl.signal)}
    catch(e){if(!ctrl.signal.aborted)report(problem(e))}
    finally{active.current=null;if(!ctrl.signal.aborted)wait(false)}
  }
  return {busy,run,error:error&&h('div',{role:'alert',className:'hv-shop-error'},error)}
}
async function offer(scope,action,values,signal){
  const receiver=composers.get(scope.sessionId)
  const draft=receiver?.text()
  const changed=()=>{throw Object.assign(Error(),{shop:'draft'})}
  if(typeof draft!=='string')changed()
  const checkout=action==='checkout'
  const result=await request(scope,checkout?'cart':'offer',{action,...values,draft,checkout,lang:l('en','zh')},signal)
  if(signal.aborted||composers.get(scope.sessionId)!==receiver||receiver.text()!==draft||!receiver.append(result.text))changed()
  if(checkout){
    // Clear the fresh selection only after the editable composer accepted it.
    await request(scope,'clear',{only:result.only})
    refresh(scope)
  }
}
function LinkDialog({href,close}){
  const cancel=useRef(null)
  const [error,set]=useState(false)
  const title=l('Open this link?','打开此链接？')
  return h(Dialog,{portal:true,role:'alertdialog',title,label:title,onClose:close,focusTrap:true,initialFocusRef:cancel,
    width:'min(440px,92vw)',className:'hv-shop-dialog',
    footer:h('div',{className:'hv-shop-actions'},btn(t('Cancel'),close,{ref:cancel}),
      btn(l('Open link','打开链接'),async()=>{
        try{await globalThis.dsBotApp.openExternal(href);close()}catch{set(true)}
      },{className:'bt-soft bt-soft-sm bt-sapp-primary'}))},
    h('div',{className:'hv-shop-address',dir:'ltr'},href),
    error&&h('div',{role:'alert'},l('Could not open this address.','无法打开此地址。')))
}

function Photo({item,scope}){
  const [index,move]=useState(0),[image,load]=useState(null),[attempt,retry]=useState(0)
  const count=item.photos.length
  useEffect(()=>{
    if(!count)return
    const ctrl=new AbortController()
    request(scope,'photo',{...refFor(item),photo:index},ctrl.signal).then(
      v=>{if(!ctrl.signal.aborted)load(v.image)},()=>{if(!ctrl.signal.aborted)load(false)})
    return ()=>ctrl.abort()
  },[attempt,index,item.fingerprint,scope.sessionId,scope.messageId])
  return h('div',{className:'hv-shop-photo',role:'region','aria-label':item.title+l(' photos',' 图片')},
    image?h('img',{src:image,alt:item.title+' '+(index+1)+' / '+count,onError:()=>load(false)}):h(ImageIcon),
    image===null&&count>0&&h('span',{role:'status'},t('Loading…')),
    image===false&&btn(t('Retry'),()=>{load(null);retry(n=>n+1)}),
    count>1&&h('div',{className:'hv-photo-pages'},item.photos.map((_,i)=>
      h('button',{type:'button',key:i,'aria-label':l('Photo ','图片 ')+(i+1)+' / '+count,'aria-pressed':i===index,
        onClick:()=>{if(index!==i){load(null);move(i)}}}))))
}

function Cart({scope,entries,close}){
  const {busy,error,run}=useShopAction()
  const title=l('Shopping cart','购物车')
  const ids=entries.map(e=>e.entryId)
  const remove=only=>run(async signal=>{
    await request(scope,'clear',{only},signal)
    refresh(scope)
    if(only.length===entries.length)close()
  })
  return h(Dialog,{portal:true,title,label:title,onClose:close,focusTrap:true,width:'min(480px,94vw)',maxHeight:'82vh',className:'hv-shop-dialog',
    footer:h('div',{className:'hv-shop-actions'},
      btn(l('Clear cart','清空购物车'),()=>remove(ids),{disabled:busy}),
      btn(l('Checkout','结算'),()=>run(async signal=>{
        await offer(scope,'checkout',{only:ids},signal)
        close()
      }),{disabled:busy,className:'bt-soft bt-soft-sm bt-sapp-primary'}))},
    h('div',{className:'hv-cart-list'},entries.map(({entryId,item})=>h('div',{className:'hv-cart-row',key:entryId},
      h('div',null,h('strong',null,item.title),h('small',null,[item.variant,item.store??new URL(item.href).hostname].filter(Boolean).join(' · '))),
      h('span',null,item.price),icon(l('Remove ','移除 ')+item.title,TrashIcon,()=>remove([entryId]),{disabled:busy})))),
    h('div',{className:'hv-shop-note'},l('Checkout adds a request to your draft. Review it before sending.','结算只填写草稿，请核对后再发送。')),error)
}
export function CartButton({sessionId,roster}){
  const scope=productScope(roster,sessionId)
  const entries=useCart(scope)
  const [open,set]=useState(false)
  useEffect(()=>{if(!entries.length)set(false)},[entries.length])
  if(!entries.length||!scope)return null
  const label=l('Shopping cart','购物车')+' · '+entries.length
  return h('div',{className:'hv-cart-button'},
    btn(label,()=>set(true),{'aria-label':label}),
    open&&h(Cart,{scope,entries,close:()=>set(false)}))
}

function Shelf({scope,code,startLine,children}){
  const [items,set]=useState(null),[attempt,retry]=useState(0)
  const [photos,reveal]=useState(false),[link,ask]=useState(null),[source,toggle]=useState(false)
  const rail=useRef(null)
  const entries=useCart(scope)
  const {run,busy,error}=useShopAction()
  useEffect(()=>{
    const ctrl=new AbortController()
    request(scope,'cards',{code,startLine},ctrl.signal).then(data=>{
      if(!ctrl.signal.aborted)set(data.items)
    },()=>{if(!ctrl.signal.aborted)set(false)})
    return ()=>ctrl.abort()
  },[scope.sessionId,scope.messageId,code,startLine,attempt])
  const showPhotos=items&&items.some(row=>row.photos.length)
  const more=items&&items.length>2
  const scroll=sign=>rail.current.scrollBy({left:sign*rail.current.clientWidth*.8,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'})
  const listing=item=>{
    const entry=entries.find(v=>v.messageId===scope.messageId&&v.index===item.index)
    const add=()=>run(async signal=>{
      await request(scope,entry?'clear':'add',entry?{only:[entry.entryId]}:refFor(item),signal)
      refresh(scope)
    })
    const draft=action=>run(signal=>offer(scope,action,refFor(item),signal))
    const buy=()=>entry?run(signal=>offer(scope,'checkout',{only:[entry.entryId]},signal)):draft('buy')
    const buyLabel=item.isHotel?l('Book','预订'):l('Buy','购买')
    const cartLabel=entry?l('In cart','已加入'):l('Add to cart','加入购物车')
    const badge=item.badge||(item.soldOut?l('Out of stock','缺货'):'')
    return h('article',{className:'hv-shop-item',key:item.index,'aria-label':item.title},
      photos&&h(Photo,{scope,item}),
      h('div',{className:'hv-shop-info'},
        h('div',{className:'hv-shop-meta'},h('span',null,item.store),badge&&h('span',{className:'hv-shop-badge'},badge)),
        item.href?h('button',{type:'button',className:'hv-shop-title',onClick:()=>ask(item.href)},item.title):h('strong',null,item.title),
        item.variant&&h('span',null,item.variant),
        (item.rating||item.reviews)&&h('small',null,[item.rating&&item.rating+' / 5',item.reviews&&l(item.reviews,item.reviews.split(' ')[0]+' 条评价')].filter(Boolean).join(' · ')),
        item.price&&h('strong',{className:'hv-shop-price'},item.price),
        h('div',{className:'hv-shop-actions'},
          item.orderHref?btn(l('View order','查看订单'),()=>ask(item.orderHref)):
          item.canBuy?btn(buyLabel,buy,{disabled:busy,'aria-label':buyLabel+' '+item.title}):
          item.notify?btn(l('Notify me','到货提醒'),()=>draft('notify'),{disabled:busy}):null,
          item.canCart&&btn(cartLabel,add,{disabled:busy,'aria-pressed':!!entry,'aria-label':cartLabel+' '+item.title}))))
  }
  return h('div',{className:'hv-shop'},
    h('div',{className:'hv-shop-bar'},
      items&&h('span',null,l('Products','商品')+' · '+items.length),
      !source&&showPhotos&&!photos&&btn(l('Show photos','显示图片'),()=>{reveal(true);rail.current.focus({preventScroll:true})}),
      !source&&more&&icon(l('Previous products','上一组商品'),ChevronLeftIcon,()=>scroll(-1)),
      !source&&more&&icon(l('Next products','下一组商品'),ChevronRightIcon,()=>scroll(1)),
      icon(l('Show source','查看源数据'),CodeIcon,()=>toggle(!source),{'aria-pressed':source})),
    source?children:items===null?h('div',{role:'status'},t('Loading…')):items===false?
      h('div',{role:'alert'},l('Could not load products.','无法加载商品。'),btn(t('Retry'),()=>{set(null);retry(n=>n+1)})):
      h('div',{className:'hv-shop-rail',ref:rail,tabIndex:0,role:'region','aria-label':l('Products','商品')},items.map(listing)),
    error,link&&h(LinkDialog,{href:link,close:()=>ask(null)}))
}

export function ProductBlock(props){
  const scope=useContext(ProductContext)
  return scope?.messageId&&props.code.length<=200000?
    h(Shelf,{...props,scope,key:JSON.stringify([scope.sessionId,scope.messageId])}):props.children
}
