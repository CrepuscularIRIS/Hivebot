// Read only the literal, side-effect-free subset of Page Kit used for askBot
// buttons. Never run code from a page, even when it looks like a JSX component.
const app=/^\s*const\s+App\s*=\s*\(\s*\)\s*=>\s*<Page\s+title="[^"<>]*"\s*>([\s\S]*)<\/Page>\s*;\s*export\s+default\s+App\s*;?\s*$/
const item=/\s*(?:<Text>([^<>{}]+)<\/Text>|<Button\s+label="([^"<>]{1,120})"\s+onClick=\{\s*\(\s*\)\s*=>\s*askBot\(\s*("(?:[^"\\\r\n]|\\.)*")\s*\)\s*\}\s*\/>)/y

export function question(value){
  const text=typeof value==='string'?value.trim():''
  if(!text || text.length>2000)throw Error('Enter a question of 1–2000 characters.')
  return text
}

export function buttonPage(page){
  if(!page.botId || page.blocks?.length!==1 || page.blocks[0].kind!=='text')return null
  const source=app.exec(page.blocks[0].text)?.[1]?.trim()
  if(!source)return null
  const parts=[]
  let offset=0,buttons=0
  while(offset<source.length){
    item.lastIndex=offset
    const match=item.exec(source)
    if(!match || parts.length>=100)return null
    offset=item.lastIndex
    if(match[1])parts.push({text:match[1]})
    else{
      try{
        const label=match[2].trim()
        if(!label)return null
        parts.push({label,text:question(JSON.parse(match[3])),index:buttons++})
      }catch{return null}
    }
  }
  return buttons?parts:null
}
