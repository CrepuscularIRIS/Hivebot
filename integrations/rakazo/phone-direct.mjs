import {networkInterfaces} from 'node:os'
import {isIPv4} from 'node:net'

export const loopback='127.0.0.1'

// A specific interface chosen by the operator. Never bind all interfaces.
export function localAddresses(interfaces=networkInterfaces()){
  const addresses=new Set([loopback])
  for(const entry of Object.values(interfaces).flat()){
    const ip=entry?.address
    if(!entry?.internal && isIPv4(ip) && /^(?:10\.|172\.(?:1[6-9]|2\d|3[01])\.|192\.168\.)/.test(ip)){
      addresses.add(ip)
    }
  }
  return [...addresses].sort((a,b)=>a===loopback?-1:b===loopback?1:a.localeCompare(b))
}

export function httpsOrigin(text){
  if(typeof text!=='string'||!text.trim()||text.length>2048) return null
  const input=text.trim()
  if(/[\s\\?#@]/.test(input)||! /^(?:https:\/\/)?[^/]+\/?$/i.test(input))return null
  try{
    const url=new URL(/^https:\/\//i.test(input)?input:'https://'+input)
    if(url.protocol!=='https:'||url.username||url.password||url.port==='0'||!url.hostname)return null
    return url.origin
  }catch{return null}
}

export function directSettings(value,addresses=localAddresses()){
  if(!value||typeof value.host!=='string'||!addresses.includes(value.host))return null
  const {host,origin=''}=value
  if(origin==='')return {host,origin}
  const normalized=httpsOrigin(origin)
  return host===loopback&&normalized?{host,origin:normalized}:null
}

export function directServer(config,port,path){
  if(!config||!port)return ''
  return (config.origin?config.origin.replace(/^https:/,'wss:'):'ws://'+config.host+':'+port)+path
}

export function sameDevices(rows,approved){
  const ids=new Set(rows.map(row=>row.id))
  return Array.isArray(approved)&&approved.length===ids.size&&
    approved.every(id=>ids.delete(id))
}
