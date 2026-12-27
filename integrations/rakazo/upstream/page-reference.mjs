// SPDX-License-Identifier: Apache-2.0
// From elie222/rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e packages/core/src/messages/page-links.ts
// Hivebot modification: extracted pageLinksAsTitles, pageLink and their helpers, transpiled with TypeScript 5.9.3.
const PAGE_ID = /^\(page:([A-Za-z0-9_-]{1,64})\)/;
// Markdown escapes only ASCII punctuation; any other backslash is part of the title.
const ESCAPABLE = /[!-/:-@[-`{-~]/;
/**
 * A code span closes at the next run of the same length. A fence closes at the next line in
 * its container with the same marker, at least as many characters, and no trailing text.
 * Unclosed fences skip to the end of their container. Closer lookup never rescans the text.
 */
function codeSkips(text) {
    const starts = [];
    const ends = [];
    const fences = [];
    // Only a fence line with nothing but spaces after it can close a block; text after it opens one.
    const closes = [];
    const root = { end: text.length };
    const containers = [root];
    const quoteMarker = / {0,3}>[ \t]?/y;
    let lineStart = 0;
    let contentStart = 0;
    for (let at = 0; at < text.length; at++) {
        if (at === lineStart) {
            contentStart = at;
            quoteMarker.lastIndex = at;
            let depth = 0;
            while (quoteMarker.test(text)) {
                contentStart = quoteMarker.lastIndex;
                depth++;
            }
            // A fenced block cannot continue after its explicit quote markers end.
            while (containers.length > depth + 1)
                containers.pop().end = at;
            while (containers.length < depth + 1)
                containers.push({ end: text.length });
        }
        const char = text.charCodeAt(at);
        if (char === 10 || (char === 13 && text.charCodeAt(at + 1) !== 10))
            lineStart = at + 1;
        if ((char !== 96 && char !== 126) || text.charCodeAt(at - 1) === char)
            continue;
        let end = at + 1;
        while (text.charCodeAt(end) === char)
            end++;
        const fence = end - at >= 3 && at - contentStart <= 3 && text.slice(contentStart, at).trim() === "";
        // Tildes mark only fences; a shorter run is plain text.
        if (char === 126 && !fence)
            continue;
        starts.push(at);
        ends.push(end);
        fences.push(fence ? containers.at(-1) : undefined);
        let rest = end;
        if (fence)
            while (text[rest] === " " || text[rest] === "\t")
                rest++;
        const after = text.charCodeAt(rest);
        closes.push(fence && (rest === text.length || after === 10 || after === 13));
    }
    const skipTo = new Int32Array(text.length);
    const nextOfLength = new Map();
    // Later fences, nearest on top, each longer than every fence above it: a shorter one behind a
    // nearer fence at least as long can close no earlier fence, so it leaves for good.
    const fenceLength = (index) => ends[index] - starts[index];
    for (let index = starts.length - 1; index >= 0; index--) {
        const start = starts[index];
        const length = ends[index] - start;
        const char = text[start] === "`" ? "`" : "~";
        const container = fences[index];
        let closer = -1;
        if (container) {
            container.later ??= { "`": [], "~": [] };
            const later = container.later[char];
            if (closes[index]) {
                while (later.length && fenceLength(later.at(-1)) < length)
                    later.pop();
                closer = later.at(-1) ?? -1;
                later.push(index);
            }
            else {
                // It closes nothing, so it keeps every later fence for earlier ones: the lengths only grow
                // down the stack, so the nearest long enough is found by halving.
                let low = 0;
                let high = later.length;
                while (low < high) {
                    const middle = (low + high) >> 1;
                    if (fenceLength(later[middle]) >= length)
                        low = middle + 1;
                    else
                        high = middle;
                }
                closer = low > 0 ? later[low - 1] : -1;
            }
        }
        else
            closer = nextOfLength.get(length) ?? -1;
        // Quoted tildes do not participate in the existing code-span scan.
        if (char === "`" || container === root)
            nextOfLength.set(length, index);
        skipTo[start] = closer >= 0 ? ends[closer] : (container?.end ?? ends[index]);
    }
    return skipTo;
}
/**
 * `[title](page:<id>)` links as their titles, in one linear pass so no input can make it slow.
 * With `link`, each is written as it returns instead. Code spans and fenced blocks are left as
 * written.
 */
export function pageLinksAsTitles(text, link) {
    const skips = text.includes("`") || text.includes("~~~") ? codeSkips(text) : null;
    let out = "";
    let copied = 0;
    let at = 0;
    while (at < text.length) {
        const char = text[at];
        if (char === "\\") {
            at += 2;
            continue;
        }
        if (char === "`" || char === "~") {
            // A backtick or tilde after an escape, inside a run or not opening a fence, is plain text.
            at = skips?.[at] || at + 1;
            continue;
        }
        if (char !== "[") {
            at += 1;
            continue;
        }
        let end = at + 1;
        let title = "";
        let closed = false;
        while (end < text.length) {
            const next = text[end];
            if (next === "\\" && ESCAPABLE.test(text[end + 1] ?? "")) {
                title += text[end + 1];
                end += 2;
            }
            else if (next === "]") {
                closed = true;
                break;
            }
            else if (next === "[" || next === "\n") {
                break;
            }
            else {
                title += next;
                end += 1;
            }
        }
        const page = closed ? PAGE_ID.exec(text.slice(end + 1, end + 2 + 6 + 64 + 1)) : null;
        if (page) {
            out += text.slice(copied, at) + (link ? link({ id: page[1], title }) : title);
            at = end + 1 + page[0].length;
            copied = at;
        }
        else {
            at = closed ? end + 1 : end;
        }
    }
    return out + text.slice(copied);
}
/** A Markdown link naming the page, to `page:<id>` unless given where it goes. */
export function pageLink(page, href = `page:${page.id}`) {
    return `[${page.title.replace(/[\r\n\u2028\u2029]+/g, " ").replace(/[\\[\]]/g, "\\$&")}](${href})`;
}
