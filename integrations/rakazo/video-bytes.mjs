// File metadata can lack a MIME type in restored DS-Bot histories.
export const maxClip=16*1024*1024
export function isClip(file,kind){
  const mime=String(file?.mediaType||file?.mimeType||file?.mime||'').split(';')[0].trim().toLowerCase()
  if(!file?.name || file.bytes>maxClip)return false
  if(!mime||mime==='application/octet-stream')return /\.mp4$/i.test(file.name)
  return kind(mime)==='video'
}

export async function attachmentBytes(chunks,signal,{allowEmpty=false}={}){
  let data,offset=0
  for await(const part of chunks){
    signal.throwIfAborted()
    if(allowEmpty&&!data&&part.done&&part.size===0&&part.nextOffset===0&&part.data.length===0)
      return new Uint8Array()
    if(!data && Number.isSafeInteger(part.size) && part.size>0 && part.size<=maxClip)
      data=new Uint8Array(part.size)
    if(!data||part.size!==data.length||!part.data.length||
      part.nextOffset!==offset+part.data.length||part.nextOffset>data.length)
      throw new Error('Invalid file chunk')
    data.set(part.data,offset)
    offset=part.nextOffset
    if(part.done && offset===data.length)return data
  }
  throw new Error('Incomplete file')
}

export const clipBytes=attachmentBytes
