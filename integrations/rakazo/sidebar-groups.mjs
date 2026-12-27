// Both Hivebot preloads share one desktop order. Embedded DS clients retain
// their original section-local pinning. Never rewrite a chat's saved section.
export const desktopPins = () => Boolean(globalThis.dsBotApp?.localDesk || globalThis.dsBotApp?.rakazo)

export function sidebarGroups(entries, sections, globalPins) {
  const before = [], after = []
  const bySection = new Map(sections.map(({id}) => [id, []]))
  for (const entry of entries) {
    const {pinned, sectionId} = entry.item
    if (globalPins && pinned) before.push(entry)
    else if (bySection.has(sectionId)) bySection.get(sectionId).push(entry)
    else (globalPins ? after : before).push(entry)
  }
  return {before, after, bySection}
}
