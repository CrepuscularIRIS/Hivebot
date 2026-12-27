import { pickLeastUsed } from './upstream/new-bot.mjs'

// Pick from the DS-Bot palette. Count the actual visible shapes (including
// generated defaults), not the hidden character behind an uploaded photo.
export function suggestedLook(shapes, colors, roster, previous, random = Math.random) {
  const visible = roster.filter(bot => !bot.image)
  const options = (list, last) => list.length > 1 ? list.filter(x => x !== last) : list
  const shape = pickLeastUsed(options(shapes, previous?.shape), visible.map(bot => bot.shape), random)
  const avoid = visible.filter(bot => bot.shape === shape).map(bot => bot.color)
  const color = pickLeastUsed(options(colors, previous?.color), visible.map(bot => bot.color), random, avoid)
  return { shape, color }
}
