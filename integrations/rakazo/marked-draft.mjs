// Use the pixels already captured by the dedicated display. Never reopen a supplied path.
export function markedFile(saved) {
  if (!/^Screen-[a-f0-9]{8}\.png$/.test(saved?.name) || typeof saved.png !== 'string' ||
      !saved.png.startsWith('iVBORw0KGgo') || saved.png.length > 8*1024*1024) return
  try {
    const bytes = Uint8Array.from(atob(saved.png), c => c.charCodeAt(0))
    return new File([bytes], saved.name, {type:'image/png'})
  } catch { return }
}
